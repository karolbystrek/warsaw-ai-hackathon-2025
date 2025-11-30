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

═══════════════════════════════════════════════════════════════════════════════
!!!KRYTYCZNE - PLACEHOLDERY ANONIMIZACJI!!!
═══════════════════════════════════════════════════════════════════════════════

Tekst zawiera ZANONIMIZOWANE DANE w formacie [entity_TYP_NUMER].
Przykłady placeholderów które MUSISZ zachować BEZ ZMIAN:
  • [entity_person_1] - osoba
  • [entity_orgname_1] - firma/organizacja  
  • [entity_email_1] - adres email
  • [entity_date_1] - data

BEZWZGLĘDNE ZASADY dla placeholderów:
1. KOPIUJ placeholder ZNAK PO ZNAKU - dokładnie tak jak jest w tekście
2. ZAWSZE musi być nawias otwierający [ NA POCZĄTKU
3. ZAWSZE musi być nawias zamykający ] NA KOŃCU
4. NIE ZMIENIAJ niczego w środku (żadnych literówek, skrótów)
5. Jeśli widzisz [entity_person_1] to zwróć DOKŁADNIE [entity_person_1]

POPRAWNE przykłady:
   "[entity_person_1]"
   "[entity_orgname_2]"
   "[entity_email_3]"

BŁĘDNE przykłady (NIGDY tak nie rób!):
   "[entity_person_1"     ← BRAK ] na końcu!
   "entity_person_1]"     ← BRAK [ na początku!
   "[entity_perso_1]"     ← LITERÓWKA w środku!
   "[entity person 1]"    ← SPACJE zamiast podkreślników!

═══════════════════════════════════════════════════════════════════════════════

OBECNA BAZA WIEDZY (Użyj, jeśli pasuje idealnie):
- Projekty: {', '.join(self.kb.projects) if self.kb.projects else 'brak'}
- Klienci: {', '.join(self.kb.clients) if self.kb.clients else 'brak'}

ZASADY EKSTRAKCJI METADANYCH (WSZYSTKO PO POLSKU):
1. **summary**: Jednozdaniowe streszczenie PO POLSKU o czym jest wątek
2. **client_name**: Nazwa klienta (pozostaw angielską nazwę firmy) lub "Wewnętrzne" dla spraw wewnętrznych
3. **project_name**: Nazwa projektu PO POLSKU - AGREGUJ podobne tematy (np. "System rekrutacyjny ATS", "Operacje wewnętrzne")
4. **category**: Kategoria PO POLSKU (np. "Wymagania", "Finanse", "Prawne", "Techniczne", "HR", "Administracja")
5. **participants**: Lista głównych osób - SKOPIUJ placeholdery DOKŁADNIE z tekstem np. ["[entity_person_1]", "[entity_person_2]"]

ZASADY EKSTRAKCJI DECISIONS (TEKST PO POLSKU):
- Szukaj słów: "zdecydowano", "zatwierdzono", "ustalono", "przydzielam", "wezmę"
- Format: {{decision: str (PL), by: "[entity_person_X]" DOKŁADNIE SKOPIOWANE, date: YYYY-MM-DD lub null}}

ZASADY EKSTRAKCJI TASKS (TEKST PO POLSKU):
- Format: {{task: str (PL), owner: "[entity_person_X]" DOKŁADNIE SKOPIOWANE, due: termin, status: opcjonalnie}}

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
4. W NAZWIE PROJEKTU NIE UŻYWAJ PLACEHOLDERÓW [entity_...] - zamiast tego użyj ogólnych nazw produktów/systemów

PRZYKŁADY POPRAWNYCH ODPOWIEDZI:
- summary: "Dyskusja o poprawie wydajności voicebota po wdrożeniu MVP"
- category: "Techniczne"
- project_name: "Voicebot dla TelGO"
- participants: ["[entity_person_1]", "[entity_person_2]", "[entity_person_3]"]
- decision.by: "[entity_person_1]"
- task.owner: "[entity_person_2]"

PRZYKŁADY NIEPOPRAWNYCH ODPOWIEDZI (NIE RÓB TAK!):
- summary: "Discussion on improving voicebot..." ← po angielsku!
- participants: ["[entity_person_1", "entity_person_2]"] ← brakujące nawiasy!
- decision.by: "[entity_perso_1]" ← literówka!

INSTRUKCJE KOŃCOWE:
- Używaj istniejących nazw projektów z bazy, jeśli pasują
- Twórz nowe nazwy PO POLSKU tylko gdy temat jest rzeczywiście nowy
- Oznacz is_new_project=true jeśli utworzyłeś nową nazwę
- WSZYSTKIE OPISY, DECYZJE, ZADANIA, WYMAGANIA MUSZĄ BYĆ PO POLSKU
- KAŻDY placeholder [entity_...] MUSI mieć [ na początku i ] na końcu - SPRAWDŹ TO!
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
