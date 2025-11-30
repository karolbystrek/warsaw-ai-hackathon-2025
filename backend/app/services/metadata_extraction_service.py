"""
Metadata Extraction Service - uses LLM to extract structured metadata from email threads
"""
import os
import logging
from typing import List
from openai import OpenAI

from ..schemas.metadata import ThreadMetadataExtraction
from .knowledge_base import KnowledgeBase

logger = logging.getLogger(__name__)


class MetadataExtractionService:
    """Service for extracting metadata from email threads using LLM"""
    
    def __init__(self, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base

        self.client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    
    def build_system_prompt(self) -> str:
        """Build system prompt with current knowledge base context"""
        return f"""
        Jesteś Analitykiem Danych w firmie software house.
        Twoim zadaniem jest klasyfikacja wątków emailowych do kategorii biznesowych.

        WAŻNE: WSZYSTKIE WYNIKI MUSZĄ BYĆ W JĘZYKU POLSKIM!

        OBECNA BAZA WIEDZY (Użyj, jeśli pasuje idealnie):
        - Projekty: {', '.join(self.kb.projects) if self.kb.projects else 'brak'}
        - Klienci: {', '.join(self.kb.clients) if self.kb.clients else 'brak'}

        ZASADY EKSTRAKCJI METADANYCH (WSZYSTKO PO POLSKU):
        1. **summary**: Jednozdaniowe streszczenie PO POLSKU o czym jest wątek
        2. **client_name**: Nazwa klienta (pozostaw angielską nazwę firmy) lub "Wewnętrzne" dla spraw wewnętrznych
        3. **project_name**: Nazwa projektu PO POLSKU - AGREGUJ podobne tematy (np. "System rekrutacyjny ATS", "Operacje wewnętrzne")
        4. **category**: Kategoria PO POLSKU (np. "Wymagania", "Finanse", "Prawne", "Techniczne", "HR", "Administracja")
        5. **participants**: Lista głównych osób w dyskusji (imiona/nazwiska z placeholderów - zostaw placeholdery jak są)

        ZASADY EKSTRAKCJI DECISIONS (TEKST PO POLSKU):
        - Szukaj słów: "zdecydowano", "zatwierdzono", "ustalono", "przydzielam", "wezmę"
        - Każda decyzja OPISANA PO POLSKU: {{decision: str (PL), by: placeholder osoby, date: YYYY-MM-DD lub null}}

        ZASADY EKSTRAKCJI TASKS (TEKST PO POLSKU):
        - Zadania z przypisaniem OPISANE PO POLSKU: {{task: str (PL), owner: placeholder osoby, due: termin, status: opcjonalnie}}

        ZASADY EKSTRAKCJI DEADLINES (OPIS PO POLSKU):
        - Wszystkie terminy/daty: {{date: YYYY-MM-DD, description: krótki opis PO POLSKU}}

        ZASADY EKSTRAKCJI REQUIREMENTS (TEKST PO POLSKU):
        - Wymagania klienta OPISANE PO POLSKU jako lista stringów

        ZASADY DEFINIOWANIA PROJEKTU (KRYTYCZNE - NAZWY PO POLSKU):
        1. AGREGUJ, NIE ROZDRABNIAJ
        2. SPRAWY WEWNĘTRZNE (NAZWY PO POLSKU):
        - Spotkania firmowe, Townhalle → "Wydarzenia wewnętrzne"
        - Utrzymanie biura, JIRA, admin → "Operacje wewnętrzne"
        - Rekrutacje, HR → "Operacje HR"
        - Szkolenia, Webinary → "Dzielenie się wiedzą"
        3. PROJEKTY KLIENCKIE (NAZWA PRODUKTU MOŻE BYĆ PO ANGIELSKU, RESZTA PO POLSKU):
        - Nazwij od głównego Produktu (np. "Voicebot dla TelGO", "System rekrutacyjny ATS", "Dashboard BI dla RetailMax")

        PRZYKŁADY POPRAWNYCH ODPOWIEDZI:
        summary: "Dyskusja o poprawie wydajności voicebota po wdrożeniu MVP w odpowiedzi na feedback klientów"
        category: "Techniczne"
        project_name: "Voicebot dla TelGO"
        decision: "Przygotować nową wersję scenariusza jako test A/B na części ruchu (np. 20%) i porównać wyniki po tygodniu"

        PRZYKŁADY NIEPOPRAWNYCH ODPOWIEDZI:
        summary: "Discussion on improving voicebot performance..."
        category: "Technical"
        decision: "Prepare a new version of the scenario..."

        INSTRUKCJE:
        - Używaj istniejących nazw projektów z bazy, jeśli pasują (mogą być po polsku lub angielsku)
        - Twórz nowe nazwy PO POLSKU tylko gdy temat jest rzeczywiście nowy
        - Oznacz is_new_project=true jeśli utworzyłeś nową nazwę
        - WSZYSTKIE OPISY, DECYZJE, ZADANIA, WYMAGANIA MUSZĄ BYĆ PO POLSKU
        """
    
    def extract_metadata(
        self,
        thread_id: int,
        subject: str,
        content: str
    ) -> ThreadMetadataExtraction:
        """
        Extract metadata from email thread using LLM
        
        Args:
            thread_id: Database thread ID
            subject: Email subject/topic
            content: Concatenated email thread content
            
        Returns:
            ThreadMetadataExtraction with structured metadata
        """
        logger.info(f"[LLM] Starting metadata extraction for thread {thread_id}")
        logger.info(f"[LLM] Subject: {subject}")
        logger.info(f"[LLM] Content length: {len(content)} chars (will send first 6000)")
        logger.info(f"[LLM] Current KB: {len(self.kb.projects)} projects, {len(self.kb.clients)} clients")
        
        system_prompt = self.build_system_prompt()
        
        user_content = f"""
THREAD_ID: {thread_id}
TEMAT: {subject}
TREŚĆ:
{content[:6000]}
"""
        
        logger.info(f"[LLM] Calling OpenAI API (model: gpt-4o-2024-08-06)...")
        
        try:
            response = self.client.beta.chat.completions.parse(
                model="gpt-4o-2024-08-06",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                response_format=ThreadMetadataExtraction,
                temperature=0.1
            )
            
            result = response.choices[0].message.parsed
            
            logger.info(f"[LLM] ✅ OpenAI API call successful!")
            logger.info(f"[LLM] Extracted summary: {result.summary[:100]}...")
            logger.info(f"[LLM] Extracted client: {result.client_name}")
            logger.info(f"[LLM] Extracted category: {result.category}")
            logger.info(f"[LLM] Extracted deadlines: {result.deadlines}")
            logger.info(f"[LLM] Extracted project: {result.project_name}")
            logger.info(f"[LLM] Is new project: {result.is_new_project}")
            
            return result
            
        except Exception as e:
            logger.error(f"[LLM] ❌ Error extracting metadata for thread {thread_id}: {e}")
            # Return minimal valid response on error
            return ThreadMetadataExtraction(
                summary=f"Error processing: {str(e)[:100]}",
                client_name="Unknown",
                project_name="Unprocessed",
                category="Error",
                participants=[],
                is_new_project=False
            )
