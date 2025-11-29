import asyncio
import logging
from sqlalchemy import select
from backend.app.database import sessionmanager
from backend.app.models import EmailMessage

logger = logging.getLogger(__name__)

def process_emails(email_ids: list[int]):
    async def _process():
        if sessionmanager.session is None:
            await sessionmanager.init_db()  # initialize on first run
        async with sessionmanager.session() as session:  # directly use async_scoped_session
            stmt = select(EmailMessage).where(EmailMessage.id.in_(email_ids))
            result = await session.execute(stmt)
            emails = result.scalars().all()
            
            if not emails:
                logger.warning(f"No emails found for IDs {email_ids}")
                return

            logger.info(f"Processing {len(emails)} emails")
            for email in emails:
                # TODO: Add actual processing logic here
                # email.processed = True # Field does not exist in model yet
                pass
                # session.add(email) # No changes to save yet
            
            await session.commit()
            logger.info("Finished processing emails")

    asyncio.run(_process())
