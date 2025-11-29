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
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models import EmailThread, EmailMessage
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
                print(f"Błąd pobierania wątku {vector_id}: {e}")
                continue
        
        return "\n".join(documents_str), file_contents_map, thread_ids

    @staticmethod
    def extract_json_from_response(content: str) -> Optional[Dict]:
        """Wyciąga JSON z odpowiedzi LLM"""
        try:
            start = content.find('{')
            end = content.rfind('}') + 1
            if start == -1 or end == 0:
                return None
            json_str = content[start:end]
            return json.loads(json_str)
        except Exception as e:
            print(f"Błąd parsowania JSON: {e}")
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
        
        print(f"[RAG] Otrzymano historię konwersacji: {len(conversation_history)} wiadomości")
            
        # A. Retrieve
        matches = self.search_pinecone(query, top_k=3)
        if not matches:
            return None
        
        # B. Hydrate
        context_text, file_contents_map, thread_ids = await self.fetch_full_content(matches)
        context_text, file_contents_map, thread_ids = await self.fetch_full_content(matches)
        
        # C. Generate
        system_prompt = """
Jesteś konkretnym asystentem biznesowym. Odpowiadasz na pytania na podstawie podanego KONTEKSTU.

ZASADY GENEROWANIA ODPOWIEDZI:
1. Odpowiedz WYŁĄCZNIE poprawnym kodem JSON. Bez Markdowna (```json), bez wstępu.
2. W polu 'answer_text' podaj TYLKO merytoryczną odpowiedź PO POLSKU ("samo mięso").
   - ZABRONIONE jest używanie zwrotów typu: "Na podstawie dostarczonych dokumentów...", "Zgodnie z plikiem...", "W tekście wspomniano...".
   - Odpowiadaj bezpośrednio na pytanie, krótko i rzeczowo PO POLSKU.
   - Nie wymieniaj nazw plików ani ID wątków w treści odpowiedzi.

3. Struktura JSON:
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
4. Każde twierdzenie poprzyj cytatem w liście 'citations'.
5. Cytat w 'exact_quote' musi być DOSŁOWNYM fragmentem tekstu (kopiuj-wklej) z sekcji TREŚĆ.
6. W 'thread_id' podaj tylko numer ID wątku (np. "25", "26")
7. W 'source_file' użyj formatu "Thread #25" gdzie 25 to ID wątku
8. WSZYSTKIE teksty (answer_text, explanation) muszą być PO POLSKU!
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
                max_tokens=1500
            )
            
            raw_content = response.choices[0].message.content
            
            # Parsowanie JSONa
            parsed_dict = self.extract_json_from_response(raw_content)
            if not parsed_dict:
                print("Błąd: Model nie zwrócił poprawnego JSONa.")
                return None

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
    async def get_thread(self, thread_id: str) -> Optional[Dict]:
        """Pobiera pełne dane wątku emailowego z bazy danych
        
        Args:
            thread_id: ID wątku (integer lub string)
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
            print(f"Błąd pobierania wątku {thread_id}: {e}")
            return None
