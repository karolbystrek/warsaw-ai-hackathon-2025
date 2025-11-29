from sqlalchemy.exc import IntegrityError
import logging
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
from ..schemas.status import StatusSchema
from ..utils.data_parser import parse_email_text
from ..utils.mail_unfucker import deanonymize_mails
from ..utils.task import process_emails
from ..utils.text_anonymizer.core import anonymize
from ..utils.text_anonymizer.core import anonymize

router = APIRouter(
    prefix="/mails",
    tags=["E-mails"],
    responses={},
)

redis_conn = Redis.from_url(settings.redis_url)

queue = Queue("emails", connection=redis_conn)
logger = logging.getLogger("m2k")


@router.get(
    "/status",
    tags=[],
    response_model=StatusSchema,
    summary="Get status",
)
async def get_status(
        ids: list[int] = Query(default=None),
        db: AsyncSession = Depends(get_db)
):
    count_query = select(func.count()).select_from(EmailMessage)
    query = select(func.count()).select_from(EmailMessage).where(EmailMessage.processed)
    
    if ids:
        count_query = count_query.where(EmailMessage.id.in_(ids))
        query = query.where(EmailMessage.id.in_(ids))
        
    count = await db.scalar(count_query)
    processed = await db.scalar(query)
    return StatusSchema(
        processed=processed,
        total_count=count
    )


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
    logger.info(f"Fetching email with ID: {email_id}")
    email = await db.scalar(
        select(EmailMessage).where(EmailMessage.id == email_id & EmailMessage.processed)
    )
    if email is None:
        logger.warning(f"Email with ID {email_id} not found")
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
    logger.info(f"Fetching emails for thread ID: {thread_id}")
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
    logger.info("Fetching all emails")
    count_query = select(func.count()).select_from(EmailMessage).where(EmailMessage.processed)
    query = select(EmailMessage).where(EmailMessage.processed).offset(offset).limit(limit)
    count = await db.scalar(count_query)
    result = await db.execute(query)
    emails = result.scalars().all()
    emails = [EmailMessageSchema.model_validate(email.to_dict()) for email in emails]
    emails = await deanonymize_mails(db, emails)
    return LimitedResponse(
        offset=offset,
        limit=limit,
        total_count=count,
        content=emails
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
    logger.info(f"Starting email upload. Received {len(files)} files.")
    saved_messages = []
    thread_ids = []

    for file in files:
        raw_bytes = await file.read()
        content = raw_bytes.decode("utf-8", errors="ignore")

        # parse_email_text zwraca listę Email (Pydantic)
        parsed_emails: list[Email] = parse_email_text(content)
        logger.info(f"Parsed {len(parsed_emails)} emails from file: {file.filename}")

        thread = EmailThread()
        db.add(thread)
        await db.flush()
        await db.refresh(thread)

        thread_ids.append(thread.id)

        # Zapisz ORYGINALNE emaile do bazy (przed anonimizacją)
        # Zapisz ORYGINALNE emaile do bazy (przed anonimizacją)
        for email in parsed_emails:
            # Konwertuj listy to/cc na stringi
            to_list = email.to if isinstance(email.to, list) else ([email.to] if email.to else [])
            to_val = ", ".join(to_list)
            
            cc_list = email.cc if isinstance(email.cc, list) else ([email.cc] if email.cc else [])
            cc_val = ", ".join(cc_list)
            
            # Konwertuj listy to/cc na stringi
            to_list = email.to if isinstance(email.to, list) else ([email.to] if email.to else [])
            to_val = ", ".join(to_list)
            
            cc_list = email.cc if isinstance(email.cc, list) else ([email.cc] if email.cc else [])
            cc_val = ", ".join(cc_list)
            
            new_email = EmailMessage(
                thread_id=thread.id,
                from_address=email.from_ or "",
                to_address=to_val,
                cc_addresses=cc_val,
                from_address=email.from_ or "",
                to_address=to_val,
                cc_addresses=cc_val,
                date=email.date,
                topic=email.topic or "",
                content=email.content or "",
                processed=False  # Oznacz jako nieprzetworzone
                topic=email.topic or "",
                content=email.content or "",
                processed=False  # Oznacz jako nieprzetworzone
            )
            saved_messages.append(new_email)

    try:
        db.add_all(saved_messages)
        await db.flush()  # Flush żeby dostać ID
        
        # Teraz możemy pobrać ID po flush
        await db.flush()  # Flush żeby dostać ID
        
        # Teraz możemy pobrać ID po flush
        email_ids = [email.id for email in saved_messages]
        
        await db.commit()  # Commit do bazy

        # Enqueue AFTER commit, żeby worker miał dane
        
        await db.commit()  # Commit do bazy

        # Enqueue AFTER commit, żeby worker miał dane
        if email_ids:
            queue.enqueue(process_emails, email_ids)
            logger.info(f"Enqueued {len(email_ids)} emails for processing.")

        logger.info(f"Successfully saved {len(saved_messages)} emails.")
        return {"status": "ok", "inserted": len(saved_messages), "email_ids": email_ids}
    except IntegrityError as e:
        logger.error(f"Database integrity error during email upload: {str(e)}")
        await db.rollback()
        raise ValueError(f"Database error: {str(e)}")
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")

