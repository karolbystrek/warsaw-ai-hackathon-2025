from backend.app.database import sessionmanager

def process_email(email_id: int):
    import asyncio
    import logging
    from backend.app.models import EmailMessage

    logger = logging.getLogger(__name__)

    async def _process():
        if sessionmanager.session is None:
            await sessionmanager.init_db()  # initialize on first run
        async with sessionmanager.session() as session:  # directly use async_scoped_session
            email = await session.get(EmailMessage, email_id)
            if not email:
                logger.warning("Email %s not found", email_id)
                return

            logger.info("Processing email ID %s", email_id)
            email.processed = True
            session.add(email)
            await session.commit()
            logger.info("Finished email ID %s", email_id)

    asyncio.run(_process())
