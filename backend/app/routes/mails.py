from sqlite3 import IntegrityError

import redis
from fastapi import APIRouter, Depends, Query, File, UploadFile
from rq import Queue
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status
from redis import Redis
from rq import Queue

from ..config import settings
from ..database import get_db
from ..models import EmailMessage, EmailThread
from ..schemas.default import Post
from ..schemas.email import Email
from ..utils.data_parser import parse_email_text
from ..utils.task import process_email

router = APIRouter(
    prefix="/mails",
    tags=[],
    responses={},
)

redis_conn = Redis.from_url(settings.redis_url)

queue = Queue("emails", connection=redis_conn)


@router.post(
    "",
    dependencies=[],
    tags=[],
    response_model=None,
    responses=None,
    status_code=status.HTTP_200_OK,
    summary="Upload emails",
    response_description="Successful Response",
)
async def upload_emails(
        files: list[UploadFile] = File(...),
        db: AsyncSession = Depends(get_db),
):
    saved_messages = []
    thread_ids = []

    for file in files:
        raw_bytes = await file.read()
        content = raw_bytes.decode("utf-8", errors="ignore")

        # parse_email_text zwraca listę Email (Pydantic)
        parsed_emails: list[Email] = parse_email_text(content)

        thread = EmailThread()
        db.add(thread)
        await db.flush()
        await db.refresh(thread)

        thread_ids.append(thread.id)

        for email in parsed_emails:
            # Jeśli masz logikę thread_id — możesz ją dobrać tu.
            # Na razie zakładamy, że thread_id = 1 albo tworzysz nowy.
            # thread_id = await ensure_thread_exists(db)

            new_email = EmailMessage(
                thread_id=thread.id,
                from_address=email.from_,
                to_address=email.to,
                cc_addresses=email.cc,
                date=email.date,
                topic=email.topic,
                content=email.content,
                identifier_key=None,
                identifier_value=None,
            )
            saved_messages.append(new_email)

    try:
        await db.flush()
        db.add_all(saved_messages)
        await db.commit()

        emails = (await db.scalars(
            select(EmailMessage).where(EmailMessage.id.in_(thread_ids))
        )).all()

        for email in emails:
            queue.enqueue(process_email, email.id)

        return {"status": "ok", "inserted": len(saved_messages)}
    except IntegrityError as e:
        await db.rollback()
        raise ValueError(f"Database error: {str(e)}")

