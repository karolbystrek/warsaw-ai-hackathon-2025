from itertools import groupby
from operator import attrgetter

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models import EmailMessage, EmailThread
from backend.app.schemas.email import EmailMessageSchema
from backend.app.schemas.thread import ThreadMessageSchema
from backend.app.utils.mail_unfucker import deanonymize_mails


async def get_threads(
        db: AsyncSession,
        thread_ids: list[int]
) -> list[ThreadMessageSchema]:
    threads_og = await db.scalars(
        select(EmailThread).where(EmailThread.id.in_(thread_ids))
    )
    threads_og = threads_og.all()
    thread_map = {t.id: t for t in threads_og}

    emails = await db.scalars(
        select(EmailMessage).where(EmailMessage.thread_id.in_(thread_ids)).order_by(EmailMessage.thread_id,
                                                                                           EmailMessage.date)
    )
    emails = emails.all()

    unfucked_emails = await deanonymize_mails(db, emails)

    threads: list[ThreadMessageSchema] = []
    for thread_id, group in groupby(unfucked_emails, key=attrgetter("thread_id")):
        threads.append(
            ThreadMessageSchema(
                thread_id=thread_id,
                emails=[e for e in group],
                project_name=thread_map[thread_id].project_name,
                client_name=None,
                category=None,
                summary=None,
                decisions=None
            )
        )
    return threads
