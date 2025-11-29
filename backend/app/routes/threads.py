from itertools import groupby
from operator import attrgetter
from typing import Optional

from sqlalchemy.exc import IntegrityError

import redis
from fastapi import APIRouter, Depends, Query, File, UploadFile, HTTPException
from rq import Queue
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status
from redis import Redis
from rq import Queue

from ..config import settings
from ..database import get_db
from ..models import EmailMessage, EmailThread
from ..models.thread import SearchBy
from ..repos.thread_repo import get_threads
from ..schemas.default import Post, LimitedResponse
from ..schemas.email import Email, EmailMessageSchema
from ..schemas.thread import ThreadMessageSchema
from ..utils.data_parser import parse_email_text
from ..utils.task import process_emails

router = APIRouter(
    prefix="",
    tags=["Threads"],
    responses={},
)


@router.get(
    "/threads/grouped",
    tags=[],
    response_model=dict[str, list[ThreadMessageSchema]],
    summary="Get all threads grouped by a field (SearchBy)",
)
async def get_threads_grouped(
        search_by: SearchBy = Query(...),
        db: AsyncSession = Depends(get_db)
):
    # Resolve the dynamic column
    column = EmailThread.__mapper__.c[search_by.value]

    # Query all threads with that field (even None)
    threads = await db.scalars(
        select(EmailThread).order_by(column)
    )
    threads = threads.all()

    # Extract IDs to fetch emails
    thread_ids = [t.id for t in threads]
    enriched_threads = await get_threads(db, thread_ids)

    # Map thread.id -> enriched schema (for fast lookup)
    enriched_map = {t.thread_id: t for t in enriched_threads}

    # Group output
    grouped: dict[str, list[ThreadMessageSchema]] = {}

    for thread in threads:
        key_value = getattr(thread, search_by.value) or "None"

        if key_value not in grouped:
            grouped[key_value] = []

        grouped[key_value].append(enriched_map[thread.id])

    return grouped


@router.get(
    "/threads/{thread_id}",
    tags=[],
    response_model=ThreadMessageSchema,
    summary="Get thread by ID",
)
async def get_thread(
        thread_id: int,
        db: AsyncSession = Depends(get_db)
):
    emails = await db.scalars(
        select(EmailMessage).where(and_(EmailMessage.thread_id == thread_id, EmailMessage.processed)).order_by(EmailMessage.date)
    )
    return ThreadMessageSchema(
        thread_id=thread_id,
        emails=[*emails]
    )


@router.get(
    "/threads",
    tags=[],
    response_model=LimitedResponse[ThreadMessageSchema],
    summary="Get all threads with search",
)
async def get_thread_all(
        search_by: Optional[SearchBy] = Query(default=None),
        search_term: str = Query(default=None),
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=1000, ge=0),
        db: AsyncSession = Depends(get_db)
):
    count_query = select(func.count()).select_from(EmailThread)
    query = select(EmailThread)

    if search_by is not None and search_term is not None:
        count_query = count_query.where(EmailThread.__mapper__.c[search_by].ilike(search_term))
        query = query.where(EmailThread.__mapper__.c[search_by].ilike(search_term))

    elif search_by is not None:
        count_query = count_query.where(EmailThread.__mapper__.c[search_by].isnot(None))
        query = query.where(EmailThread.__mapper__.c[search_by].isnot(None))

    threads = await db.scalars(query)
    threads = threads.all()
    thread_ids = [t.id for t in threads]
    count = await db.scalar(count_query)

    return LimitedResponse(
        offset=offset,
        limit=limit,
        total_count=count,
        content=await get_threads(db, thread_ids)
    )





# ============================================================
#  GET ALL PROJECT NAMES (UNIQUELY)
# ============================================================
@router.get(
    "/projects",
    tags=["Threads"],
    response_model=list[str],
    summary="Get all projects",
)
async def get_projects_all(
        db: AsyncSession = Depends(get_db),
):
    threads = await db.scalars(select(EmailThread))
    threads = threads.all()

    projects = set()

    for t in threads:
        if t.metadata_ and "project" in t.metadata_:
            projects.add(t.metadata_["project"])

    return sorted(projects)


# ============================================================
#  GET THREADS BY PROJECT NAME
# ============================================================
@router.get(
    "/projects/{project_name}",
    tags=["Threads"],
    response_model=LimitedResponse[ThreadMessageSchema],
    summary="Get threads by project",
)
async def get_threads_by_project(
        project_name: str,
        offset: int = Query(default=0, ge=0),
        limit: int = Query(default=1000, ge=0),
        db: AsyncSession = Depends(get_db),
):
    # Find matching thread IDs
    query = select(EmailThread).where(
        EmailThread.metadata_["project"].as_string() == project_name
    )

    threads = await db.scalars(query)
    threads = threads.all()
    thread_ids = [t.id for t in threads]

    count = len(thread_ids)
    content = await get_threads(db, thread_ids)

    return LimitedResponse(
        offset=offset,
        limit=limit,
        total_count=count,
        content=content
    )


# ============================================================
#  CLOSEST DEADLINE
# ============================================================
@router.get(
    "/deadlines/closest",
    tags=["Threads"],
    response_model=ThreadMessageSchema,
    summary="Get the thread with the closest deadline",
)
async def closest_deadline(
        db: AsyncSession = Depends(get_db),
):
    threads = await db.scalars(select(EmailThread))
    threads = threads.all()

    with_deadlines = [
        t for t in threads
        if t.metadata_ and "deadline" in t.metadata_
    ]

    if not with_deadlines:
        return None

    # convert ISO string → datetime
    from datetime import datetime
    with_deadlines.sort(
        key=lambda x: datetime.fromisoformat(x.metadata_["deadline"])
    )

    closest = with_deadlines[0]

    grouped = await get_threads(db, [closest.id])
    return grouped[0]


# ============================================================
#  CLOSEST DECISION
# ============================================================
@router.get(
    "/decisions/closest",
    tags=["Threads"],
    response_model=ThreadMessageSchema,
    summary="Get the thread with the closest decision time",
)
async def closest_decision(
        db: AsyncSession = Depends(get_db),
):
    threads = await db.scalars(select(EmailThread))
    threads = threads.all()

    with_decisions = [
        t for t in threads
        if t.metadata_ and "decision_date" in t.metadata_
    ]

    if not with_decisions:
        return None

    from datetime import datetime
    with_decisions.sort(
        key=lambda x: datetime.fromisoformat(
            x.metadata_["decision_date"]
        )
    )

    closest = with_decisions[0]

    grouped = await get_threads(db, [closest.id])
    return grouped[0]