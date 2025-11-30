import asyncio
import logging
from sqlalchemy import select
from backend.app.database import sessionmanager
from backend.app.models import EmailMessage, EmailThread
from backend.app.models.anonymizer_mapping import AnonymizerMapping
from backend.app.utils.text_anonymizer.core import anonymize
from backend.app.services.knowledge_base import KnowledgeBase
from backend.app.services.metadata_extraction_service import MetadataExtractionService
from backend.app.services.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)

# Initialize global knowledge base and embedding service
knowledge_base = KnowledgeBase(filepath="/code/knowledge_base.json")
embedding_service = EmbeddingService()

def process_emails(email_ids: list[int]):
    """
    Background task do anonimizacji i ekstrakcji metadanych z emaili.
    
    Flow:
    1. Pobierz oryginalne emaile z bazy (processed=False)
    2. Pogrupuj po thread_id
    3. Dla każdego wątku:
       - Zanonimizuj wszystkie emaile
       - Stwórz mapowanie (Placeholder -> Original)
       - Wyekstrahuj metadane przez LLM (summary, project, decisions, tasks)
       - Połącz mapowanie + metadane LLM w metadata_
       - Nadpisz emaile zanonimizowanymi danymi
       - Zapisz metadata_ do EmailThread
       - Oznacz processed=True
    """
    async def _process():
        if sessionmanager.session is None:
            await sessionmanager.init_db()
            
        async with sessionmanager.session() as session:
            logger.info(f"[TASK START] Processing email IDs: {email_ids}")
            
            # Pobierz emaile do przetworzenia
            stmt = select(EmailMessage).where(EmailMessage.id.in_(email_ids))
            result = await session.execute(stmt)
            emails = result.scalars().all()
            
            if not emails:
                logger.warning(f"[TASK ERROR] No emails found for IDs {email_ids}")
                return

            logger.info(f"[TASK] Found {len(emails)} emails to process")
            
            # Pogrupuj emaile po thread_id
            threads_dict = {}
            for email in emails:
                if email.thread_id not in threads_dict:
                    threads_dict[email.thread_id] = []
                threads_dict[email.thread_id].append(email)
            
            logger.info(f"[TASK] Emails grouped into {len(threads_dict)} threads: {list(threads_dict.keys())}")
            
            # Przetwórz każdy wątek
            for thread_id, thread_emails in threads_dict.items():
                logger.info(f"[THREAD {thread_id}] ============================================")
                logger.info(f"[THREAD {thread_id}] Starting processing with {len(thread_emails)} emails")
                
                # Mapa anonimizacji dla całego wątku (Original -> Placeholder)
                thread_anonymization_map = {}
                
                logger.info(f"[THREAD {thread_id}] STEP 1: Anonymizing all emails in thread...")
                
                # Zanonimizuj każdy email w wątku
                for idx, email in enumerate(thread_emails, 1):
                    logger.info(f"[THREAD {thread_id}] Anonymizing email {idx}/{len(thread_emails)} (ID: {email.id})")
                    
                    # Anonimizuj każde pole osobno
                    from_anon, thread_anonymization_map = anonymize(
                        email.from_address or "", thread_anonymization_map
                    )
                    
                    to_anon, thread_anonymization_map = anonymize(
                        email.to_address or "", thread_anonymization_map
                    )
                    
                    cc_anon, thread_anonymization_map = anonymize(
                        email.cc_addresses or "", thread_anonymization_map
                    )
                    
                    topic_anon, thread_anonymization_map = anonymize(
                        email.topic or "", thread_anonymization_map
                    )
                    
                    content_anon, thread_anonymization_map = anonymize(
                        email.content or "", thread_anonymization_map
                    )
                    
                    logger.info(f"[THREAD {thread_id}] Email {idx} anonymized: {len(thread_anonymization_map)} entities found so far")
                    
                    # Nadpisz danymi zanonimizowanymi
                    email.from_address = from_anon
                    email.to_address = to_anon
                    email.cc_addresses = cc_anon
                    email.topic = topic_anon
                    email.content = content_anon
                    email.processed = True
                    
                    session.add(email)
                
                logger.info(f"[THREAD {thread_id}] STEP 1 COMPLETE: All {len(thread_emails)} emails anonymized")
                logger.info(f"[THREAD {thread_id}] Total entities anonymized: {len(thread_anonymization_map)}")
                
                # Odwróć mapę: Placeholder -> Original (do zapisania w metadata_)
                reverse_map = {v: k for k, v in thread_anonymization_map.items()}
                logger.info(f"[THREAD {thread_id}] Reverse mapping created: {len(reverse_map)} placeholders")
                

                try:
                    # Pobierz wszystkie istniejące mapowania z bazy do dict (entity -> AnonymizerMapping object)
                    stmt_map = select(AnonymizerMapping)
                    result_map = await session.execute(stmt_map)
                    existing_objs = result_map.scalars().all()
                    existing_entities = {obj.entity for obj in existing_objs}
                    logger.info(f"[THREAD {thread_id}] Found {len(existing_entities)} existing anonymizer mappings in DB")

                    # Dodaj tylko te, których jeszcze nie ma
                    new_count = 0
                    for placeholder, original in reverse_map.items():
                        if placeholder not in existing_entities:
                            session.add(AnonymizerMapping(entity=placeholder, name=original))
                            new_count += 1

                    logger.info(f"[THREAD {thread_id}] Queued {new_count} new anonymizer mappings for insert")
                except Exception as e:
                    logger.warning(f"[THREAD {thread_id}] Error while saving anonymizer mappings: {e}")






                # KROK 2: Ekstrakcja metadanych przez LLM
                logger.info(f"[THREAD {thread_id}] STEP 2: Extracting metadata using LLM...")
                metadata_service = MetadataExtractionService(knowledge_base)
                
                # Zbierz zanonimizowany content
                full_content = "\n\n---\n\n".join([
                    f"From: {email.from_address}\nTo: {email.to_address}\nDate: {email.date}\nSubject: {email.topic}\n\n{email.content}"
                    for email in thread_emails
                ])
                
                logger.info(f"[THREAD {thread_id}] Prepared anonymized content ({len(full_content)} chars) for LLM")
                logger.info(f"[THREAD {thread_id}] Calling LLM to extract metadata...")
                
                # Wyekstrahuj metadane
                llm_result = metadata_service.extract_metadata(
                    thread_id=thread_id,
                    subject=thread_emails[0].topic if thread_emails else "",
                    content=full_content
                )
                
                logger.info(f"[THREAD {thread_id}] LLM extraction complete!")
                logger.info(f"[THREAD {thread_id}]   - Summary: {llm_result.summary[:100]}...")
                logger.info(f"[THREAD {thread_id}]   - Client: {llm_result.client_name}")
                logger.info(f"[THREAD {thread_id}]   - Project: {llm_result.project_name}")
                logger.info(f"[THREAD {thread_id}]   - Category: {llm_result.category}")
                logger.info(f"[THREAD {thread_id}]   - New Project?: {llm_result.is_new_project}")
                logger.info(f"[THREAD {thread_id}]   - Participants: {llm_result.participants}")
                logger.info(f"[THREAD {thread_id}]   - Decisions: {len(llm_result.decisions) if llm_result.decisions else 0}")
                logger.info(f"[THREAD {thread_id}]   - Tasks: {len(llm_result.tasks) if llm_result.tasks else 0}")
                logger.info(f"[THREAD {thread_id}]   - Deadlines: {len(llm_result.deadlines) if llm_result.deadlines else 0}")
                
                # Aktualizuj knowledge base jeśli znaleziono nowe projekty
                if llm_result.is_new_project:
                    logger.info(f"[THREAD {thread_id}] NEW PROJECT detected! Updating knowledge base...")
                knowledge_base.update(llm_result)
                knowledge_base.save()
                logger.info(f"[THREAD {thread_id}] Knowledge base updated and saved")
                
                # Połącz mapowanie anonimizacji + metadane LLM w jednym dict

                llm_map = {}

                logger.info(f"[THREAD {thread_id}] STEP 3: Merging anonymization map + LLM metadata...")
                llm_map["_llm_summary"] = llm_result.summary
                llm_map["_llm_client"] = llm_result.client_name
                llm_map["_llm_project"] = llm_result.project_name
                llm_map["_llm_category"] = llm_result.category
                llm_map["_llm_participants"] = llm_result.participants
                llm_map["_llm_is_new_project"] = llm_result.is_new_project
                
                # Dodaj structured data jako stringi JSON
                if llm_result.deadlines:
                    llm_map["_llm_deadlines"] = str([d.dict() for d in llm_result.deadlines])
                if llm_result.decisions:
                    llm_map["_llm_decisions"] = str([d.dict() for d in llm_result.decisions])
                if llm_result.tasks:
                    llm_map["_llm_tasks"] = str([t.dict() for t in llm_result.tasks])
                if llm_result.client_requirements:
                    llm_map["_llm_requirements"] = str(llm_result.client_requirements)
                
                # Dodaj podstawowe metadane
                if thread_emails:
                    llm_map["_original_subject"] = thread_emails[0].topic or ""
                    llm_map["_emails_count"] = str(len(thread_emails))
                
                logger.info(f"[THREAD {thread_id}] Final metadata_ has {len(reverse_map)} keys")
                
                # Zaktualizuj thread z metadata_
                logger.info(f"[THREAD {thread_id}] STEP 4: Saving metadata to EmailThread...")
                stmt_thread = select(EmailThread).where(EmailThread.id == thread_id)
                result_thread = await session.execute(stmt_thread)
                thread = result_thread.scalar_one_or_none()
                
                if thread:
                    # Zapisz pełne metadata
                    thread.metadata_ = llm_map
                    
                    # Zapisz denormalizowane pola dla szybszego wyszukiwania
                    thread.project_name = llm_result.project_name
                    thread.client_name = llm_result.client_name
                    thread.category = llm_result.category
                    thread.summary = llm_result.summary
                    
                    session.add(thread)
                    logger.info(f"[THREAD {thread_id}] ✅ EmailThread.metadata_ + denormalized fields saved successfully!")
                    logger.info(f"[THREAD {thread_id}]   - project_name: {thread.project_name}")
                    logger.info(f"[THREAD {thread_id}]   - client_name: {thread.client_name}")
                    logger.info(f"[THREAD {thread_id}]   - category: {thread.category}")
                    logger.info(f"[THREAD {thread_id}]   - summary: {thread.summary[:100]}...")
                    
                    # KROK 5: GENEROWANIE EMBEDDINGU I ZAPIS DO PINECONE
                    logger.info(f"[THREAD {thread_id}] STEP 5: Generating embedding and uploading to Pinecone...")
                    
                    # Przygotuj dane dla embeddingu
                    messages_for_embedding = []
                    for email in thread_emails:
                        messages_for_embedding.append({
                            'from': email.from_address,
                            'to': email.to_address,
                            'subject': email.topic,
                            'content': email.content,
                            'date': str(email.date) if email.date else ''
                        })
                    
                    # Wywołaj embedding service
                    embedding_success = embedding_service.process_thread(
                        thread_id=thread_id,
                        thread_metadata=reverse_map,
                        messages=messages_for_embedding
                    )
                    
                    if embedding_success:
                        logger.info(f"[THREAD {thread_id}] ✅ Pinecone indexing successful!")
                    else:
                        logger.warning(f"[THREAD {thread_id}] ⚠️ Pinecone indexing failed (continuing anyway)")
                    
                    logger.info(f"[THREAD {thread_id}] ============================================")
                else:
                    logger.error(f"[THREAD {thread_id}] ❌ ERROR: Thread not found in database!")
            
            logger.info(f"[TASK] Committing all changes to database...")
            await session.commit()
            logger.info(f"[TASK] ✅ COMMIT SUCCESS!")
            logger.info(f"[TASK] Summary: Processed {len(emails)} emails from {len(threads_dict)} threads")
            logger.info(f"=" * 80)
            logger.info(f"🎉 TASK COMPLETE!")
            logger.info(f"=" * 80)

    asyncio.run(_process())
