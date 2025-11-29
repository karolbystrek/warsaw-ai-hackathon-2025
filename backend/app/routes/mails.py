from sqlalchemy.exc import IntegrityError

import redis
from fastapi import APIRouter, Depends, Query, File, UploadFile, HTTPException
from rq import Queue
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status
from redis import Redis
from rq import Queue

from ..config import settings
from ..database import get_db
from ..models import EmailMessage, EmailThread
from ..schemas.default import Post, LimitedResponse
from ..schemas.email import Email, EmailMessageSchema
from ..utils.data_parser import parse_email_text
from ..utils.task import process_emails

router = APIRouter(
    prefix="/mails",
    tags=["E-mails"],
    responses={},
)

redis_conn = Redis.from_url(settings.redis_url)

queue = Queue("emails", connection=redis_conn)


@router.get(
    "/{email_id}",
    tags=[],
    response_model=EmailMessageSchema,
    summary="Get email by ID",
)
async def get_email(
        email_id: int,
        db: AsyncSession = Depends(get_db)
):
    email = await db.scalar(
        select(EmailMessage).where(EmailMessage.id == email_id & EmailMessage.processed)
    )
    if email is None:
        raise HTTPException(status_code=404, detail="Email not found")
    return email


@router.get(
    "/thread/{thread_id}",
    tags=[],
    response_model=LimitedResponse[EmailMessageSchema],
    summary="Get emails by thread ID",
)
async def get_emails_by_thread(
        thread_id: int,
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=1000, ge=0),
        db: AsyncSession = Depends(get_db)
):
    count_query = select(func.count()).select_from(EmailMessage).where(EmailMessage.thread_id == thread_id)
    query = select(EmailMessage).where(EmailMessage.thread_id == thread_id & EmailMessage.processed).offset(offset).limit(limit)
    count = await db.scalar(count_query)
    result = await db.execute(query)
    emails = result.scalars().all()
    return LimitedResponse(
        offset=offset,
        limit=limit,
        total_count=count,
        content=[*emails]
    )


@router.get(
    "",
    tags=[],
    response_model=LimitedResponse[EmailMessageSchema],
    summary="Get all emails",
)
async def get_all_emails(
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=1000, ge=0),
        db: AsyncSession = Depends(get_db)
):
    count_query = select(func.count()).select_from(EmailMessage).where(EmailMessage.processed)
    query = select(EmailMessage).where(EmailMessage.processed).offset(offset).limit(limit)
    count = await db.scalar(count_query)
    result = await db.execute(query)
    emails = result.scalars().all()
    return LimitedResponse(
        offset=offset,
        limit=limit,
        total_count=count,
        content=[*emails]
    )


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
                content=email.content
            )
            saved_messages.append(new_email)

    try:
        db.add_all(saved_messages)
        await db.flush()

        email_ids = [email.id for email in saved_messages]
        await db.commit()

        if email_ids:
            queue.enqueue(process_emails, email_ids)

        return {"status": "ok", "inserted": len(saved_messages)}
    except IntegrityError as e:
        await db.rollback()
        raise ValueError(f"Database error: {str(e)}")
