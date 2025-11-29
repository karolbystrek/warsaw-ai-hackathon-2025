from itertools import groupby
from operator import attrgetter
from typing import Optional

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
from ..models.thread import SearchBy
from ..schemas.default import Post, LimitedResponse
from ..schemas.email import Email, EmailMessageSchema
from ..schemas.thread import ThreadMessageSchema
from ..utils.data_parser import parse_email_text
from ..utils.task import process_emails

router = APIRouter(
    prefix="/threads",
    tags=["Threads"],
    responses={},
)


@router.get(
    "/{thread_id}",
    tags=[],
    response_model=ThreadMessageSchema,
    summary="Get thread by ID",
)
async def get_thread(
        thread_id: int,
        db: AsyncSession = Depends(get_db)
):
    emails = await db.scalars(
        select(EmailMessage).where(EmailMessage.thread_id == thread_id & EmailMessage.processed).order_by(EmailMessage.date)
    )
    return ThreadMessageSchema(
        thread_id=thread_id,
        emails=[*emails]
    )


@router.get(
    "",
    tags=[],
    response_model=LimitedResponse[ThreadMessageSchema],
    summary="Get all threads with search",
)
async def get_thread_all(
        # search_by: Optional[SearchBy] = Query(default=None),
        search_term: str = Query(default=None),
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=1000, ge=0),
        db: AsyncSession = Depends(get_db)
):
    count_query = select(func.count()).select_from(EmailMessage).where(EmailMessage.processed)
    query = select(EmailMessage).where(EmailMessage.processed).order_by(EmailMessage.thread_id, EmailMessage.date)

    # if search_by is not None and search_term is not None:
    #     count_query.where(EmailMessage.__mapper__.c[search_by].ilike(search_term))
    #     query.where(EmailMessage.__mapper__.c[search_by].ilike(search_term))
    #
    # elif search_by is not None:
    #     count_query.where(EmailMessage.__mapper__.c[search_by])
    #     query.where(EmailMessage.__mapper__.c[search_by])

    emails = await db.scalars(query)
    count = await db.scalar(count_query)
    emails = emails.all()

    threads: list[ThreadMessageSchema] = []
    for thread_id, group in groupby(emails, key=attrgetter("thread_id")):
        threads.append(
            ThreadMessageSchema(
                thread_id=thread_id,
                emails=[EmailMessageSchema.from_orm(e) for e in group]
            )
        )

    return LimitedResponse(
        offset=offset,
        limit=limit,
        total_count=count,
        content=threads
    )


@router.get(
    "",
    tags=[],
    response_model=list[str],
    summary="Get all threads with search",
)
async def get_categories_all(
        db: AsyncSession = Depends(get_db)
):
    ...
