import asyncio
import logging
from sqlalchemy import select
from backend.app.database import sessionmanager
from backend.app.models import EmailMessage, EmailThread
from backend.app.utils.text_anonymizer.core import anonymize

logger = logging.getLogger(__name__)

def process_emails(email_ids: list[int]):
    """
    Background task do anonimizacji emaili.
    
    Flow:
    1. Pobierz oryginalne emaile z bazy (processed=False)
    2. Pogrupuj po thread_id
    3. Dla każdego wątku:
       - Zanonimizuj wszystkie emaile
       - Stwórz metadata_ (Placeholder -> Original)
       - Nadpisz emaile zanonimizowanymi danymi
       - Zapisz metadata_ do EmailThread
       - Oznacz processed=True
    """
    async def _process():
        if sessionmanager.session is None:
            await sessionmanager.init_db()
            
        async with sessionmanager.session() as session:
            # Pobierz emaile do przetworzenia
            stmt = select(EmailMessage).where(EmailMessage.id.in_(email_ids))
            result = await session.execute(stmt)
            emails = result.scalars().all()
            
            if not emails:
                logger.warning(f"No emails found for IDs {email_ids}")
                return

            logger.info(f"Processing {len(emails)} emails for anonymization")
            
            # Pogrupuj emaile po thread_id
            threads_dict = {}
            for email in emails:
                if email.thread_id not in threads_dict:
                    threads_dict[email.thread_id] = []
                threads_dict[email.thread_id].append(email)
            
            # Przetwórz każdy wątek
            for thread_id, thread_emails in threads_dict.items():
                logger.info(f"Anonymizing thread {thread_id} with {len(thread_emails)} emails")
                
                # Mapa anonimizacji dla całego wątku (Original -> Placeholder)
                thread_anonymization_map = {}
                
                # Zanonimizuj każdy email w wątku
                for email in thread_emails:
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
                    
                    # Nadpisz danymi zanonimizowanymi
                    email.from_address = from_anon
                    email.to_address = to_anon
                    email.cc_addresses = cc_anon
                    email.topic = topic_anon
                    email.content = content_anon
                    email.processed = True
                    
                    session.add(email)
                
                # Odwróć mapę: Placeholder -> Original (do zapisania w metadata_)
                reverse_map = {v: k for k, v in thread_anonymization_map.items()}
                
                # Dodaj metadane
                if thread_emails:
                    reverse_map["_original_subject"] = thread_emails[0].topic or ""
                    reverse_map["_emails_count"] = len(thread_emails)
                
                # Zaktualizuj thread z metadata_
                stmt_thread = select(EmailThread).where(EmailThread.id == thread_id)
                result_thread = await session.execute(stmt_thread)
                thread = result_thread.scalar_one_or_none()
                
                if thread:
                    thread.metadata_ = reverse_map
                    session.add(thread)
                    logger.info(f"Thread {thread_id}: anonymization complete, {len(reverse_map)} mappings saved")
            
            await session.commit()
            logger.info(f"Finished anonymizing {len(emails)} emails from {len(threads_dict)} threads")

    asyncio.run(_process())
