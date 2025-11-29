from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from backend.app.models import EmailMessage, EmailThread
from backend.app.schemas.email import EmailMessageSchema
from backend.app.utils.text_anonymizer.core import deanonymize


async def deanonymize_mails(
        db: AsyncSession,
        emails: List[EmailMessage]
) -> List[EmailMessageSchema]:
    """
    Deanonymizes a list of EmailMessages using the metadata stored in their associated EmailThreads.
    Returns a list of Pydantic EmailMessageSchemas with the original (deanonymized) content.
    """
    
    if not emails:
        return []

    # 1. Collect all unique thread IDs to fetch metadata efficiently
    thread_ids = list(set(e.thread_id for e in emails))
    
    stmt = select(EmailThread).where(EmailThread.id.in_(thread_ids))
    result = await db.execute(stmt)
    threads = result.scalars().all()
    
    # Map thread_id -> anonymization_map
    thread_maps = {
        t.id: t.metadata_ for t in threads if t.metadata_
    }
    
    deanonymized_results = []
    
    for email in emails:
        anonymization_map = thread_maps.get(email.thread_id)
        
        if not anonymization_map:
            # If no metadata found, return as is
            deanonymized_results.append(EmailMessageSchema.model_validate(email))
            continue
            
        # 3. Deanonymize fields
        from_deanonymized = deanonymize(email.from_address or "", anonymization_map)
        to_deanonymized = deanonymize(email.to_address or "", anonymization_map)
        
        cc_deanonymized = None
        if email.cc_addresses:
            cc_deanonymized = deanonymize(email.cc_addresses, anonymization_map)
            
        topic_deanonymized = deanonymize(email.topic or "", anonymization_map)
        content_deanonymized = deanonymize(email.content or "", anonymization_map)
        
        # 4. Construct the Pydantic model
        schema = EmailMessageSchema(
            id=email.id,
            thread_id=email.thread_id,
            from_address=from_deanonymized,
            to_address=to_deanonymized,
            cc_addresses=cc_deanonymized,
            date=email.date,
            topic=topic_deanonymized,
            content=content_deanonymized,
            processed=email.processed
        )
        deanonymized_results.append(schema)
        
    return deanonymized_results
