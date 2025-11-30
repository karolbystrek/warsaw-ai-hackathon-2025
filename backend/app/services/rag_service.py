"""
RAG Service - logika wyszukiwania i odpowiadania na pytania
Przepisane z notebooka clastering.ipynb
"""
import json
import os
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
                
                # Zapisz dla późniejszego matchowania cytatów
                file_contents_map[str(thread.id)] = full_context
                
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
    def find_best_quote_match(original_text: str, ai_quote: str) -> str:
        """Znajduje dokładny cytat w tekście, ignorując białe znaki"""
        if not original_text or not ai_quote:
            return ai_quote

        norm_orig = ""
        indices_map = []
        
        for i, char in enumerate(original_text):
            if not char.isspace():
                norm_orig += char.lower()
                indices_map.append(i)

        norm_quote = "".join(c.lower() for c in ai_quote if not c.isspace())

        if not norm_quote:
            return ai_quote

        try:
            start_norm = norm_orig.find(norm_quote)
            
            if start_norm == -1:
                cutoff = len(norm_quote) // 2
                if cutoff > 10:
                    start_norm = norm_orig.find(norm_quote[:cutoff])
                    if start_norm != -1:
                        end_norm = start_norm + len(norm_quote)
                        if end_norm > len(indices_map):
                            end_norm = len(indices_map)
                    else:
                        return ai_quote
                else:
                    return ai_quote
            else:
                end_norm = start_norm + len(norm_quote)

            start_real = indices_map[start_norm]
            end_real = indices_map[end_norm - 1] + 1
            
            return original_text[start_real:end_real]

        except Exception as e:
            print(f"Błąd matchowania cytatu: {e}")
            return ai_quote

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

3. Każde twierdzenie poprzyj cytatem w liście 'citations'.
4. Cytat w 'exact_quote' musi być DOSŁOWNYM fragmentem tekstu z sekcji TREŚĆ dostarczonego KONTEKSTU.
5. W 'thread_id' podaj tylko numer ID wątku (np. "25", "26")
6. W 'source_file' użyj formatu "Thread #25" gdzie 25 to ID wątku
7. WSZYSTKIE teksty (answer_text, explanation) muszą być PO POLSKU!
8. Jeśli w historii już była odpowiedź na podobne pytanie, dostarcz UZUPEŁNIAJĄCE informacje, nie powtarzaj tego samego.

PRZYKŁAD POPRAWNEJ ODPOWIEDZI (TYLKO TO, NIC WIĘCEJ):
{"answer_text": "Projekt obejmował wdrożenie systemu CRM dla firmy X.", "citations": [{"source_file": "Thread #15", "thread_id": "15", "exact_quote": "Wdrożenie systemu CRM dla firmy X", "explanation": "Główny cel projektu"}]}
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
            
            response = self.client_llm.chat.completions.create(
                model="speakleash/Bielik-11B-v2.6-Instruct",
                messages=messages,
                temperature=0.1,
                max_tokens=1500,
                # Próbuj wymusić format JSON (może nie działać na wszystkich modelach)
                # response_format={"type": "json_object"}
            )
            
            raw_content = response.choices[0].message.content
            print(f"[RAG] Surowa odpowiedź LLM (pierwsze 300 znaków): {raw_content[:300]}")
            
            # Parsowanie JSONa
            parsed_dict = self.extract_json_from_response(raw_content)
            if not parsed_dict:
                print(f"Błąd: Model nie zwrócił poprawnego JSONa.")
                print(f"[RAG] Pełna odpowiedź modelu:\n{raw_content}")
                
                # Spróbuj awaryjnie - jeśli jest answer_text jako tekst bez JSON
                # zwróć przynajmniej pustą odpowiedź zamiast None
                return RAGResponse(
                    answer_text="Przepraszam, wystąpił problem z formatowaniem odpowiedzi. Spróbuj zadać pytanie ponownie.",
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
            for citation in result.citations:
                # thread_id to klucz w file_contents_map (np. "25", "26")
                original_source = file_contents_map.get(citation.thread_id)
                if original_source:
                    real_quote = self.find_best_quote_match(
                        original_source, 
                        citation.exact_quote
                    )
                    citation.exact_quote = real_quote
            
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
