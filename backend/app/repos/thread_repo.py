import ast
import json
from itertools import groupby
import logging
from operator import attrgetter

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models import EmailMessage, EmailThread
from backend.app.models.anonymizer_mapping import AnonymizerMapping
from backend.app.schemas.email import EmailMessageSchema
from backend.app.schemas.thread import ThreadMessageSchema
from backend.app.utils.mail_unfucker import deanonymize_mails
from backend.app.utils.text_anonymizer.core import deanonymize, unfuck_with_or_without_braces

logger = logging.getLogger("m2k")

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
        thread = thread_map.get(thread_id)

        identifiers = thread.metadata_ or {}

        anonymization_map = await db.scalars(
            select(AnonymizerMapping)
        )
        anonymization_map = {obj.entity: obj.name for obj in anonymization_map}

        # ...existing code...
        decisions_str = identifiers.get("_llm_decisions", None)

        if decisions_str:
            de_anon_des = unfuck_with_or_without_braces(decisions_str, anonymization_map)
            try:
                parsed = ast.literal_eval(de_anon_des)
            except Exception:
                parsed = de_anon_des
        else:
            parsed = []
            

        
        threads.append(
            ThreadMessageSchema(
                thread_id=thread_id,
                project_name=thread.project_name,
                client_name=thread.client_name,
                category=thread.category,
                summary=thread.summary,
                decisions=parsed,
                emails=[e for e in group]
            )
        )
    return threads
