"""
RAG Service - logika wyszukiwania i odpowiadania na pytania
Przepisane z notebooka clastering.ipynb
"""
import json
import os
import re
from typing import List, Dict, Optional
from pydantic import BaseModel, Field, ValidationError
from openai import OpenAI
from pinecone import Pinecone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models import EmailThread, EmailMessage


class Citation(BaseModel):
    source_file: str
    thread_id: str
    exact_quote: str
    explanation: str


class RAGResponse(BaseModel):
    answer_text: str
    citations: List[Citation]
    thread_ids: List[str]  # Lista unikalnych thread_id z kontekstu


class RAGService:
    def __init__(self, db_session: Optional[AsyncSession] = None):
        # Klient do embeddings (OpenAI)
        self.client_embeddings = OpenAI(api_key=settings.openai_api_key)
        
        # Klient do LLM (Bielik na PLGrid)
        self.client_llm = OpenAI(
            api_key=settings.cyfronet_api_key,
            base_url="https://llmlab.plgrid.pl/api/v1"
        )
        
        # Pinecone
        pc = Pinecone(api_key=settings.pinecone_api_key)
        self.index = pc.Index(settings.pinecone_index_name)
        
        self.namespace = "emails"
        self.db_session = db_session  # Database session dla dostępu do wątków

    def get_embedding(self, text: str) -> List[float]:
        """Generuje embedding dla tekstu używając OpenAI"""
        text = text.replace("\n", " ")
        safe_text = text[:30000]
        
        response = self.client_embeddings.embeddings.create(
            input=[safe_text],
            model="text-embedding-3-small"
        )
        return response.data[0].embedding

    def rewrite_query_with_context(self, query: str, conversation_history: List[Dict]) -> str:
        """Przepisuje pytanie użytkownika jako samodzielne zapytanie, uwzględniając kontekst historii konwersacji.
        
        Args:
            query: Aktualne pytanie użytkownika
            conversation_history: Historia konwersacji
            
        Returns:
            Przepisane pytanie jako samodzielne zapytanie (standalone query)
        """
        if not conversation_history:
            return query
        
        # Weź tylko ostatnie 2-3 pary pytanie-odpowiedź (max 6 wiadomości)
        recent_history = conversation_history[-6:]
        
        # Zbuduj kontekst z historii (bez cytatów, tylko meritum)
        history_text = ""
        for msg in recent_history:
            role = msg.get('role', '')
            content = msg.get('content', '')
            
            # Usuń cytaty z odpowiedzi asystenta
            if role == 'assistant' and '[CYTATY Z POPRZEDNIEJ ODPOWIEDZI]:' in content:
                content = content.split('[CYTATY Z POPRZEDNIEJ ODPOWIEDZI]:')[0].strip()
            
            # Skróć długie odpowiedzi
            if len(content) > 300:
                content = content[:300] + "..."
            
            if role == 'user':
                history_text += f"Użytkownik zapytał: {content}\n"
            elif role == 'assistant':
                history_text += f"Asystent odpowiedział: {content}\n"
        
        # System prompt dla query rewriting
        rewrite_prompt = f"""Przepisz poniższe pytanie użytkownika jako samodzielne, kompletne zapytanie, uwzględniając kontekst poprzedniej konwersacji.

HISTORIA KONWERSACJI:
{history_text}

AKTUALNE PYTANIE: {query}

ZASADY:
1. Jeśli pytanie odnosi się do czegoś z poprzedniej konwersacji (np. "a co z tym?", "powiedz więcej", "jaki był deadline?"), 
   dodaj konkretny kontekst z historii.
2. Przepisane pytanie powinno być zrozumiałe samo w sobie, bez potrzeby czytania historii.
3. Zachowaj język polski.
4. Bądź zwięzły - maksymalnie 2-3 zdania.
5. Zwróć TYLKO przepisane pytanie, bez żadnych dodatkowych komentarzy.

PRZEPISANE PYTANIE:"""

        try:
            response = self.client_llm.chat.completions.create(
                model="speakleash/Bielik-11B-v2.6-Instruct",
                messages=[
                    {"role": "system", "content": "Jesteś asystentem pomocnym w przepisywaniu pytań. Zwracasz tylko przepisane pytanie, bez dodatkowych komentarzy."},
                    {"role": "user", "content": rewrite_prompt}
                ],
                temperature=0.3,
                max_tokens=200
            )
            
            rewritten = response.choices[0].message.content.strip()
            
            # Usuń ewentualne ozdobniki (cudzysłowy, "Przepisane pytanie:" itp.)
            rewritten = rewritten.strip('"\'')
            if rewritten.startswith("Przepisane pytanie:"):
                rewritten = rewritten[len("Przepisane pytanie:"):].strip()
            
            print(f"[RAG Query Rewriting]")
            print(f"  Oryginalne pytanie: {query}")
            print(f"  Przepisane pytanie: {rewritten}")
            
            return rewritten
            
        except Exception as e:
            print(f"[RAG] Błąd podczas query rewriting: {e}")
            print(f"[RAG] Używam oryginalnego pytania")
            return query
    
    def search_pinecone(self, query: str, top_k: int = 3) -> List[Dict]:
        """Wyszukuje najbardziej podobne dokumenty w Pinecone"""
        query_vector = self.get_embedding(query)
        
        results = self.index.query(
            vector=query_vector,
            top_k=top_k,
            include_metadata=True,
            namespace=self.namespace
        )
        return results['matches']

    async def fetch_full_content(self, matches: List[Dict]) -> tuple[str, Dict[str, str], List[str]]:
        """Pobiera pełną treść dokumentów z bazy danych PostgreSQL
        
        Args:
            matches: Lista wyników z Pinecone z metadanymi (zawiera thread_id jako ID)
        
        Returns:
            tuple: (context_text, file_contents_map, thread_ids)
        """
        if not self.db_session:
            raise ValueError("Database session not provided to RAGService")
        
        documents_str = []
        file_contents_map = {}
        thread_ids = []
        
        for match in matches:
            try:
                # Używamy thread_id z metadanych Pinecone (np. "32")
                thread_id_str = match['metadata'].get('thread_id')
                if not thread_id_str:
                    print(f"Match {match['id']} nie ma thread_id w metadanych")
                    continue
                
                thread_id = int(thread_id_str)
                
                # Pobierz thread z bazy danych po ID
                thread = await self.db_session.get(EmailThread, thread_id)
                
                if not thread:
                    print(f"Thread {thread_id} not found in database")
                    continue
                
                # Pobierz wszystkie emaile z tego wątku
                stmt_emails = select(EmailMessage).where(
                    EmailMessage.thread_id == thread.id
                ).order_by(EmailMessage.date)
                
                result_emails = await self.db_session.execute(stmt_emails)
                emails = result_emails.scalars().all()
                
                if not emails:
                    continue
                
                # Używamy samego numeru (bez prefiksu "thread_") jako thread_id
                thread_ids.append(thread_id_str)
                
                # Zbuduj context z emaili (zanonimizowany)
                full_context = ""
                for email in emails:
                    email_context = f"""
Od: {email.from_address}
Do: {email.to_address}
Data: {email.date}
Temat: {email.topic}

{email.content}

---
"""
                    full_context += email_context
                
                # Pobierz metadane (project, client, summary)
                project_name = thread.project_name or "Nieznany"
                client_name = thread.client_name or "Nieznany"
                subject = emails[0].topic if emails else ""
                summary = thread.summary or ""
                
                doc_context = f"""
--- DOKUMENT ID: Thread #{thread.id} ---
PROJEKT: {project_name}
KLIENT: {client_name}
STRESZCZENIE: {summary}
TEMAT: {subject}
TREŚĆ:
{full_context}
-------------------------------
"""
                documents_str.append(doc_context)
                
                # Zapisz TYLKO treść emaili dla matchowania cytatów
                # (bez metadanych - cytaty powinny być tylko z treści emaili)
                file_contents_map[str(thread.id)] = full_context
                
            except Exception as e:
                print(f"Błąd pobierania wątku {thread_id_str}: {e}")
                continue
        
        return "\n".join(documents_str), file_contents_map, thread_ids

    @staticmethod
    def extract_json_from_response(content: str) -> Optional[Dict]:
        """Wyciąga JSON z odpowiedzi LLM - obsługuje różne formatowania"""
        if not content:
            return None
            
        try:
            # Usuń markdown code blocks jeśli są
            content = content.strip()
            if content.startswith('```'):
                # Usuń ```json lub ```
                content = content.split('\n', 1)[1] if '\n' in content else content
                content = content.rsplit('```', 1)[0] if '```' in content else content
            
            content = content.strip()
            
            # Znajdź pierwszy { i ostatni }
            start = content.find('{')
            end = content.rfind('}') + 1
            
            if start == -1 or end == 0:
                print(f"Nie znaleziono nawiasów JSON w odpowiedzi. Pierwsze 200 znaków: {content[:200]}")
                return None
            
            json_str = content[start:end]
            
            # Spróbuj sparsować
            parsed = json.loads(json_str)
            
            # Sprawdź czy ma wymagane klucze
            if not isinstance(parsed, dict):
                print(f"Odpowiedź nie jest obiektem JSON: {type(parsed)}")
                return None
                
            if 'answer_text' not in parsed:
                print(f"Brak pola 'answer_text' w odpowiedzi. Klucze: {parsed.keys()}")
                return None
            
            if 'citations' not in parsed:
                print(f"Brak pola 'citations' w odpowiedzi. Dodaję pustą listę.")
                parsed['citations'] = []
            
            return parsed
            
        except json.JSONDecodeError as e:
            print(f"Błąd parsowania JSON: {e}")
            print(f"Fragment JSON: {content[max(0, start):min(len(content), end+50)]}")
            return None
        except Exception as e:
            print(f"Nieoczekiwany błąd parsowania: {e}")
            return None

    @staticmethod
    def normalize_text_for_display(text: str) -> str:
        """Normalizuje tekst dla wyświetlania - zachowuje strukturę, tylko zmniejsza białe znaki"""
        # Zamień wielokrotne spacje/tabulatory na pojedyncze
        normalized = re.sub(r'[ \t]+', ' ', text)
        # Zamień wielokrotne nowe linie na pojedyncze
        normalized = re.sub(r'\n\s*\n', '\n', normalized)
        # Usuń spacje na początku i końcu
        return normalized.strip()
    
    @staticmethod
    def normalize_text_for_comparison(text: str) -> str:
        """Normalizuje tekst dla porównywania - agresywna normalizacja"""
        # Usuń myślniki używane do formatowania list (- na początku linii)
        text = re.sub(r'^\s*-\s*', '', text, flags=re.MULTILINE)
        # Usuń wielokrotne kropki (...)
        text = re.sub(r'\.{2,}', '', text)
        # Zamień wszystkie białe znaki na pojedyncze spacje
        text = re.sub(r'\s+', ' ', text)
        # Usuń interpunkcję która może się różnić (: , ; na końcu)
        text = re.sub(r'[,:;]+\s*$', '', text)
        text = re.sub(r'[,:;]+\s+', ' ', text)
        # Lowercase
        return text.strip().lower()
    
    @staticmethod
    def calculate_similarity(text1: str, text2: str) -> float:
        """Oblicza podobieństwo między dwoma tekstami (0.0-1.0) używając SequenceMatcher"""
        from difflib import SequenceMatcher
        
        # Agresywna normalizacja dla porównywania
        norm1 = RAGService.normalize_text_for_comparison(text1)
        norm2 = RAGService.normalize_text_for_comparison(text2)
        
        if not norm1 or not norm2:
            return 0.0
        
        return SequenceMatcher(None, norm1, norm2).ratio()
    
    @staticmethod
    def find_best_quote_match(original_text: str, ai_quote: str, similarity_threshold: float = 0.85) -> tuple[str, bool, float]:
        """Znajduje dokładny cytat w tekście, ignorując różnice w białych znakach, z opcją fuzzy matching
        
        Args:
            original_text: Oryginalny tekst w którym szukamy cytatu
            ai_quote: Cytat zwrócony przez LLM
            similarity_threshold: Próg podobieństwa (0.0-1.0) powyżej którego uznajemy cytat za poprawny
        
        Returns:
            tuple: (matched_quote, is_exact_match, similarity_score)
                - matched_quote: znaleziony cytat lub oryginalny jeśli nie znaleziono
                - is_exact_match: True jeśli podobieństwo >= similarity_threshold
                - similarity_score: wynik podobieństwa 0.0-1.0
        """
        if not original_text or not ai_quote:
            return ai_quote, False, 0.0

        # Normalizuj oba teksty dla porównywania (agresywna normalizacja)
        norm_original = RAGService.normalize_text_for_comparison(original_text)
        norm_quote = RAGService.normalize_text_for_comparison(ai_quote)

        if not norm_quote:
            return ai_quote, False, 0.0

        try:
            # Najpierw spróbuj znaleźć dokładne dopasowanie (po normalizacji)
            start_pos = norm_original.find(norm_quote)
            
            if start_pos != -1:
                # Znaleziono dokładne dopasowanie po normalizacji
                # Teraz musimy znaleźć odpowiadający fragment w ORYGINALNYM tekście
                end_pos = start_pos + len(norm_quote)
                
                print(f"[MATCH DEBUG] Znaleziono dopasowanie w norm_original:")
                print(f"  start_pos={start_pos}, end_pos={end_pos}")
                print(f"  norm_quote (len={len(norm_quote)}): '{norm_quote[:100]}...'")
                print(f"  norm_original fragment: '{norm_original[start_pos:end_pos][:100]}...'")
                
                # PROSTA STRATEGIA: Zamiast mapowania indeksów znak-po-znaku,
                # znajdź pozycję w oryginalnym tekście używając przybliżonego offsetu
                
                # Oblicz współczynnik kompresji (ile znaków w norm_original na 1 znak oryginalnego)
                compression_ratio = len(norm_original) / len(original_text) if len(original_text) > 0 else 1.0
                
                print(f"  Długość original_text: {len(original_text)}")
                print(f"  Długość norm_original: {len(norm_original)}")
                print(f"  Compression ratio: {compression_ratio:.3f}")
                
                # Szukaj dokładnego dopasowania cytatu w oryginalnym tekście
                # używając różnych normalizacji
                search_variations = [
                    ai_quote.strip(),  # Oryginalny cytat bez białych znaków na krańcach
                    ai_quote,  # Oryginalny cytat bez zmian
                ]
                
                matched_text = None
                for variation in search_variations:
                    if variation in original_text:
                        matched_text = variation
                        print(f"[MATCH DEBUG] ✓ Znaleziono dokładny cytat w original_text (długość: {len(matched_text)})")
                        break
                
                if matched_text:
                    return matched_text, True, 1.0
                
                # Jeśli nie znaleziono dokładnego, spróbuj znaleźć "w okolicy"
                # Użyj przybliżonego offsetu
                approx_start = int(start_pos / compression_ratio)
                approx_end = int(end_pos / compression_ratio)
                
                # Dodaj margines bezpieczeństwa (±10%)
                margin = int((approx_end - approx_start) * 0.1)
                approx_start = max(0, approx_start - margin)
                approx_end = min(len(original_text), approx_end + margin)
                
                print(f"  Przybliżony zakres w original_text: [{approx_start}:{approx_end}]")
                
                # Wyciągnij fragment i spróbuj znaleźć najlepsze dopasowanie
                candidate_text = original_text[approx_start:approx_end]
                
                print(f"  Candidate text (len={len(candidate_text)}): '{candidate_text[:100]}...'")
                
                # Normalizuj oba i znajdź pozycję
                norm_candidate = RAGService.normalize_text_for_comparison(candidate_text)
                
                if norm_quote in norm_candidate:
                    # Znaleziono w kandydacie
                    offset_in_candidate = norm_candidate.find(norm_quote)
                    print(f"  Znaleziono w norm_candidate na pozycji: {offset_in_candidate}")
                    
                    # Mapuj offset z powrotem do candidate_text
                    # Proste podejście: zwróć cały fragment który zawiera cytat
                    # (może być dłuższy, ale będzie poprawny)
                    matched_text = candidate_text.strip()
                    
                    # Spróbuj przyciąć do cytatu
                    # Szukamy najdłuższego wspólnego podciągu
                    best_match_start = 0
                    best_match_len = 0
                    
                    for i in range(len(candidate_text)):
                        for j in range(i + len(ai_quote) - 10, min(len(candidate_text) + 1, i + len(ai_quote) + 10)):
                            fragment = candidate_text[i:j]
                            norm_fragment = RAGService.normalize_text_for_comparison(fragment)
                            
                            if norm_fragment == norm_quote:
                                if j - i > best_match_len:
                                    best_match_len = j - i
                                    best_match_start = i
                                    matched_text = fragment
                    
                    print(f"  ✓ Znaleziono matched_text (len={len(matched_text)}): '{matched_text[:100]}...'")
                    return matched_text, True, 1.0
                
                # Fallback: zwróć fragment z norm_original (bez formatowania)
                print(f"  ✗ Nie udało się zmapować - zwracam fragment z norm_original")
                return norm_original[start_pos:end_pos], True, 1.0
            
            # Nie znaleziono dokładnego dopasowania - spróbuj fuzzy matching
            # Podziel znormalizowany tekst na słowa i szukaj najbardziej podobnego fragmentu
            words_original = norm_original.split()
            words_quote = norm_quote.split()
            
            if len(words_quote) == 0:
                return ai_quote, False, 0.0
            
            best_match = ai_quote
            best_similarity = 0.0
            best_start = 0
            best_end = len(words_quote)
            
            # Szukaj w oknach przesuwnych (po słowach, nie po znakach)
            window_size = min(len(words_quote) * 2, len(words_original))
            
            for i in range(len(words_original) - len(words_quote) + 1):
                # Weź fragment o wielkości cytatu
                end_idx = min(i + window_size, len(words_original))
                fragment_words = words_original[i:end_idx]
                fragment = ' '.join(fragment_words)
                
                # Oblicz podobieństwo
                similarity = RAGService.calculate_similarity(fragment, norm_quote)
                
                if similarity > best_similarity:
                    best_similarity = similarity
                    if similarity >= similarity_threshold:
                        # Zapisz zakres słów
                        best_start = i
                        best_end = min(i + len(words_quote), len(words_original))
            
            # Jeśli znaleziono wystarczająco podobny fragment
            if best_similarity >= similarity_threshold:
                matched_text = ' '.join(words_original[best_start:best_end])
                return matched_text, True, best_similarity
            
            # Jeśli podobieństwo jest zbyt niskie, zwróć oryginalny cytat
            return ai_quote, False, best_similarity

        except Exception as e:
            print(f"Błąd matchowania cytatu: {e}")
            import traceback
            traceback.print_exc()
            return ai_quote, False, 0.0

    async def ask(self, query: str, conversation_history: Optional[List[Dict]] = None) -> Optional[RAGResponse]:
        """Główna funkcja RAG - odpowiada na pytanie używając Bielika
        
        Args:
            query: Pytanie użytkownika
            conversation_history: Lista poprzednich wiadomości w formacie [{"role": "user", "content": "..."}, ...]
        """
        if conversation_history is None:
            conversation_history = []
        
        print(f"[RAG] Otrzymano pytanie: '{query}'")
        print(f"[RAG] Historia konwersacji: {len(conversation_history)} wiadomości")
        if conversation_history:
            for i, msg in enumerate(conversation_history):
                role = msg.get('role', 'unknown')
                content_preview = msg.get('content', '')[:100] + '...' if len(msg.get('content', '')) > 100 else msg.get('content', '')
                print(f"[RAG]   [{i+1}] {role}: {content_preview}")
        
        # QUERY REWRITING: Przepisz pytanie jako samodzielne zapytanie uwzględniając historię
        # To znacznie poprawi jakość wyszukiwania dla pytań kontynuujących rozmowę
        search_query = query
        if conversation_history:
            search_query = self.rewrite_query_with_context(query, conversation_history)
        else:
            print(f"[RAG] Brak historii - używam oryginalnego pytania")
            
        # A. Retrieve - używamy przepisanego pytania do embeddingu
        matches = self.search_pinecone(search_query, top_k=3)
        if not matches:
            return None
        
        # B. Hydrate
        context_text, file_contents_map, thread_ids = await self.fetch_full_content(matches)
        
        # C. Generate
        system_prompt = """
Jesteś konkretnym asystentem biznesowym. Odpowiadasz na pytania na podstawie podanego KONTEKSTU oraz poprzedniej HISTORII KONWERSACJI.

WAŻNE: 
- Historia konwersacji zawiera poprzednie pytania, odpowiedzi ORAZ cytaty ze źródeł. Możesz odnosić się do tych cytatów!
- Pytanie użytkownika mogło zostać przepisane dla lepszego wyszukiwania, ale odpowiadaj na INTENCJĘ użytkownika.
- Jeśli użytkownik pyta "co jeszcze?" lub "powiedz więcej", szukaj dodatkowych informacji w KONTEKŚCIE lub wykorzystaj szczegóły z historii.

KRYTYCZNE ZASADY FORMATU:
- MUSISZ zwrócić TYLKO i WYŁĄCZNIE poprawny JSON
- NIE dodawaj żadnego tekstu przed ani po JSONie
- NIE używaj markdown (```json ani ```)
- NIE dodawaj żadnych komentarzy
- Pierwszy znak odpowiedzi MUSI być {
- Ostatni znak odpowiedzi MUSI być }

ZASADY GENEROWANIA ODPOWIEDZI:
1. Format odpowiedzi to TYLKO czysty JSON (bez formatowania markdown):
{
  "answer_text": "Konkretna treść odpowiedzi PO POLSKU...",
  "citations": [
     {
       "source_file": "Thread #ID",
       "thread_id": "ID",
       "exact_quote": "dosłowny cytat z treści",
       "explanation": "krótkie wyjaśnienie PO POLSKU"
     }
  ]
}

2. W polu 'answer_text' podaj TYLKO merytoryczną odpowiedź PO POLSKU ("samo mięso").
   - ZABRONIONE jest używanie zwrotów typu: "Na podstawie dostarczonych dokumentów...", "Zgodnie z plikiem...", "W tekście wspomniano...".
   - Odpowiadaj bezpośrednio na pytanie, krótko i rzeczowo PO POLSKU.
   - Nie wymieniaj nazw plików ani ID wątków w treści odpowiedzi.
   - Wykorzystuj kontekst z poprzednich pytań w tej konwersacji (jeśli są).
   - Jeśli pytanie odnosi się do wcześniejszych odpowiedzi (np. "a co z tym projektem?", "jaki był deadline?"), 
     użyj informacji z historii konwersacji i cytatów, które tam były, ORAZ szukaj nowych szczegółów w KONTEKŚCIE.
   - Jeśli odpowiadasz na pytanie kontynuujące (np. "co jeszcze?"), dostarcz NOWE informacje z KONTEKSTU, które nie były jeszcze wymienione.

3. KRYTYCZNE: Każde twierdzenie poprzyj cytatem w liście 'citations'.
4. ABSOLUTNIE ZABRONIONE jest tworzenie cytatów:
   - NIE parafrazuj treści
   - NIE streszczaj treści
   - NIE twórz cytatów na podstawie interpretacji
   - UŻYJ TYLKO dosłownych fragmentów tekstu, które występują w sekcji KONTEKST
   - Cytat w 'exact_quote' MUSI być DOSŁOWNYM, NIEMODYFIKOWANYM fragmentem z KONTEKSTU (TREŚĆ lub metadane)
   - Jeśli nie możesz znaleźć dosłownego cytatu, lepiej nie dodawaj tego twierdzenia
5. W 'thread_id' podaj tylko numer ID wątku (np. "25", "26")
6. W 'source_file' użyj formatu "Thread #25" gdzie 25 to ID wątku
7. WSZYSTKIE teksty (answer_text, explanation) muszą być PO POLSKU!
8. Jeśli w historii już była odpowiedź na podobne pytanie, dostarcz UZUPEŁNIAJĄCE informacje, nie powtarzaj tego samego.
9. Każdy cytat musi być WERYFIKOWALNY - musi faktycznie występować w dostarczonym KONTEKŚCIE.

PRZYKŁAD POPRAWNEJ ODPOWIEDZI (TYLKO TO, NIC WIĘCEJ):
{"answer_text": "Projekt obejmował wdrożenie systemu CRM dla firmy X.", "citations": [{"source_file": "Thread #15", "thread_id": "15", "exact_quote": "Wdrożenie systemu CRM dla firmy X", "explanation": "Główny cel projektu"}]}

PRZYKŁAD NIEPOPRAWNEJ ODPOWIEDZI (NIE RÓB TEGO):
{"answer_text": "...", "citations": [{"exact_quote": "System został wdrożony skutecznie", ...}]}  ← ZŁE! To parafrazowanie, nie dosłowny cytat!
"""
        
        try:
            # Budujemy listę wiadomości dla Bielika z historią konwersacji
            messages = [
                {"role": "system", "content": system_prompt}
            ]
            
            # Dodaj historię konwersacji (jeśli istnieje)
            # Historia zawiera poprzednie pytania użytkownika i odpowiedzi asystenta
            if conversation_history:
                messages.extend(conversation_history)
            
            # Dodaj bieżące pytanie z kontekstem RAG
            messages.append({
                "role": "user", 
                "content": f"PYTANIE: {query}\n\nKONTEKST:\n{context_text}"
            })
            
            # RETRY MECHANISM: Próbuj do 3 razy z coraz surowszymi promptami
            max_retries = 3
            parsed_dict = None
            raw_content = None
            
            for attempt in range(1, max_retries + 1):
                print(f"\n[RAG] ═══ PRÓBA {attempt}/{max_retries} ═══")
                
                # Progresywnie zaostrzaj prompt przy kolejnych próbach
                if attempt == 1:
                    # Pierwsza próba - standardowy prompt
                    current_messages = messages.copy()
                elif attempt == 2:
                    # Druga próba - dodaj ostrzeżenie przed pytaniem
                    current_messages = messages[:-1].copy()  # Wszystkie oprócz ostatniego
                    current_messages.append({
                        "role": "user",
                        "content": f"""KRYTYCZNE: Twoja poprzednia odpowiedź nie była poprawnym JSONem!

MUSISZ zwrócić TYLKO czysty JSON:
- Pierwszy znak: {{
- Ostatni znak: }}
- BEZ tekstu przed/po JSONie
- BEZ markdown (```json)
- BEZ komentarzy

PYTANIE: {query}

KONTEKST:
{context_text}"""
                    })
                else:  # attempt == 3
                    # Trzecia próba - maksymalnie surowy prompt
                    current_messages = [
                        {"role": "system", "content": "Zwróć TYLKO czysty JSON. Pierwszy znak: {, ostatni znak: }. ZERO tekstu poza JSONem."},
                        {
                            "role": "user",
                            "content": f"""Zwróć TYLKO ten JSON (zastąp ... faktycznymi danymi):
{{"answer_text": "...", "citations": [{{"source_file": "Thread #...", "thread_id": "...", "exact_quote": "...", "explanation": "..."}}]}}

Pytanie: {query}
Kontekst: {context_text[:1000]}"""  # Skróć kontekst przy 3. próbie
                        }
                    ]
                
                try:
                    response = self.client_llm.chat.completions.create(
                        model="speakleash/Bielik-11B-v2.6-Instruct",
                        messages=current_messages,
                        temperature=0.1 if attempt <= 2 else 0.0,  # Obniż temperature przy 3. próbie
                        max_tokens=1500,
                    )
                    
                    raw_content = response.choices[0].message.content
                    print(f"[RAG] Surowa odpowiedź LLM (pierwsze 300 znaków): {raw_content[:300]}")
                    
                    # Parsowanie JSONa
                    parsed_dict = self.extract_json_from_response(raw_content)
                    
                    if parsed_dict:
                        print(f"[RAG] ✓ Sukces! JSON sparsowany po {attempt} próbie/próbach")
                        break  # Sukces - wychodzimy z pętli
                    else:
                        print(f"[RAG] ✗ Próba {attempt} nie zwróciła poprawnego JSONa")
                        if attempt < max_retries:
                            print(f"[RAG] Powtarzam z surowszym promptem...")
                        
                except Exception as e:
                    print(f"[RAG] ✗ Błąd w próbie {attempt}: {e}")
                    if attempt == max_retries:
                        raise
            
            # Po wszystkich próbach - sprawdź czy udało się
            if not parsed_dict:
                print(f"\n[RAG] ✗✗✗ PORAŻKA: Nie udało się uzyskać poprawnego JSONa po {max_retries} próbach")
                print(f"[RAG] Pełna odpowiedź z ostatniej próby:\n{raw_content}")
                
                # Awaryjny fallback
                return RAGResponse(
                    answer_text="Przepraszam, wystąpił problem z formatowaniem odpowiedzi. Model nie zwrócił poprawnego JSONa po 3 próbach. Spróbuj przeformułować pytanie.",
                    citations=[],
                    thread_ids=thread_ids
                )

            # Dodaj thread_ids do wyniku
            parsed_dict['thread_ids'] = thread_ids

            # Walidacja
            try:
                result = RAGResponse(**parsed_dict)
            except ValidationError as e:
                print(f"Błąd walidacji: {e}")
                return None
            
            # Naprawa cytatów - używamy thread_id aby znaleźć właściwy tekst
            citation_stats = {"exact": 0, "fuzzy": 0, "not_found": 0}
            
            for i, citation in enumerate(result.citations):
                # thread_id to klucz w file_contents_map (np. "25", "26")
                original_source = file_contents_map.get(citation.thread_id)
                if original_source:
                    real_quote, is_match, similarity = self.find_best_quote_match(
                        original_source, 
                        citation.exact_quote,
                        similarity_threshold=0.85  # 85% podobieństwa
                    )
                    
                    # Logowanie walidacji cytatu
                    if similarity >= 0.99:
                        # Prawie 100% podobieństwa - doskonały match
                        citation_stats["exact"] += 1
                        print(f"[RAG] Cytat {i+1}: ✓ DOKŁADNE DOPASOWANIE (podobieństwo: {similarity:.1%})")
                    elif is_match:
                        # Podobieństwo >= 85% - akceptowalne
                        citation_stats["fuzzy"] += 1
                        print(f"[RAG] Cytat {i+1}: ✓ FUZZY MATCH (podobieństwo: {similarity:.1%})")
                        if len(citation.exact_quote) > 100 and len(real_quote) > 100:
                            print(f"  LLM zwrócił: '{citation.exact_quote[:100]}...'")
                            print(f"  Znaleziono: '{real_quote[:100]}...'")
                    else:
                        # Podobieństwo < 85% - potencjalna halucynacja
                        citation_stats["not_found"] += 1
                        print(f"[RAG] Cytat {i+1}: ✗ NIE ZNALEZIONO (podobieństwo: {similarity:.1%})")
                        print(f"  LLM zwrócił: '{citation.exact_quote[:150]}...'")
                        print(f"  OSTRZEŻENIE: Model mógł wygenerować nieistniejący cytat (halucynacja)!")
                    
                    citation.exact_quote = real_quote
                else:
                    citation_stats["not_found"] += 1
                    print(f"[RAG] Cytat {i+1}: ✗ Brak kontekstu dla thread_id={citation.thread_id}")
            
            # Podsumowanie walidacji
            total_citations = len(result.citations)
            if total_citations > 0:
                print(f"\n[RAG] Podsumowanie walidacji cytatów:")
                print(f"  Dokładne (>99%): {citation_stats['exact']}/{total_citations}")
                print(f"  Fuzzy match (85-99%): {citation_stats['fuzzy']}/{total_citations}")
                print(f"  Nie znalezione (<85%): {citation_stats['not_found']}/{total_citations}")
                
                acceptance_rate = (citation_stats['exact'] + citation_stats['fuzzy']) / total_citations * 100
                print(f"  Wskaźnik akceptacji: {acceptance_rate:.1f}%")
                
                if citation_stats["not_found"] > 0:
                    print(f"  ⚠ UWAGA: {citation_stats['not_found']} cytatów nie przeszło progu 85% podobieństwa!")
                    print(f"  To może oznaczać halucynacje modelu.")
            
            return result

        except Exception as e:
            print(f"Błąd komunikacji z LLM: {e}")
            return None

    async def get_thread(self, thread_id: str) -> Optional[Dict]:
        """Pobiera pełne dane wątku emailowego z bazy danych
        
        Args:
            thread_id: ID wątku (integer lub string)
            
        Returns:
            Dict z danymi wątku lub None jeśli nie znaleziono
        """
        if not self.db_session:
            raise ValueError("Database session not provided to RAGService")
        
        try:
            # Konwertuj thread_id na int jeśli to możliwe
            thread_id_int = int(thread_id) if thread_id.isdigit() else None
            
            if thread_id_int:
                # Pobierz thread po ID
                thread = await self.db_session.get(EmailThread, thread_id_int)
            else:
                # Szukaj w metadata_ (jeśli to placeholder jak <thread_001>)
                stmt = select(EmailThread).where(
                    EmailThread.metadata_.isnot(None)
                )
                result = await self.db_session.execute(stmt)
                threads = result.scalars().all()
                
                # Znajdź thread który ma ten identyfikator
                thread = None
                for t in threads:
                    if t.metadata_ and thread_id in t.metadata_:
                        thread = t
                        break
            
            if not thread:
                return None
            
            # Pobierz wszystkie emaile z wątku
            stmt_emails = select(EmailMessage).where(
                EmailMessage.thread_id == thread.id
            ).order_by(EmailMessage.date)
            
            result_emails = await self.db_session.execute(stmt_emails)
            emails = result_emails.scalars().all()
            
            # Zbuduj strukturę odpowiedzi
            metadata = {
                "thread_id": thread.id,
                "started_at": str(thread.started_at) if thread.started_at else None,
                "last_message_at": str(thread.last_message_at) if thread.last_message_at else None,
            }
            
            # Dodaj identifiers jeśli są
            if thread.metadata_:
                metadata.update(thread.metadata_)
            
            # Pierwsza wiadomość jako podstawowe info
            if emails:
                first_email = emails[0]
                metadata["subject"] = first_email.topic
                metadata["from"] = first_email.from_address
                metadata["to"] = first_email.to_address
            
            # Zbuduj pełny context
            messages = []
            for email in emails:
                messages.append({
                    "id": email.id,
                    "from": email.from_address,
                    "to": email.to_address,
                    "cc": email.cc_addresses,
                    "date": str(email.date) if email.date else None,
                    "subject": email.topic,
                    "content": email.content
                })
            
            return {
                "thread_id": str(thread.id),
                "source_file": f"thread_{thread.id}.txt",
                "metadata": metadata,
                "original_data": {
                    "messages": messages,
                    "total_messages": len(messages)
                }
            }
            
        except Exception as e:
            print(f"Błąd pobierania wątku {thread_id}: {e}")
            return None
