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
    unfucked_emails = emails
    # unfucked_emails = await deanonymize_mails(db, emails)

    threads: list[ThreadMessageSchema] = []
    for thread_id, group in groupby(unfucked_emails, key=attrgetter("thread_id")):
        thread = thread_map.get(thread_id)
        identifiers = thread.metadata_ or {}

        threads.append(
            ThreadMessageSchema(
                thread_id=thread_id,
                project_name=identifiers.get("project_name", None),
                client_name=identifiers.get("client_name", None),
                category=identifiers.get("category", None),
                summary=identifiers.get("summary", None),
                decisions=identifiers.get("decisions", None),
                emails=[EmailMessageSchema.from_orm(e) for e in group]
            )
        )
    return threads
