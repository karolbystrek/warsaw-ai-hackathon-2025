import ast
import logging
from itertools import groupby
from operator import attrgetter
from typing import Optional, Any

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
from ..models import EmailMessage, EmailThread, AnonymizerMapping
from ..models.thread import SearchBy
from ..repos.thread_repo import get_threads
from ..schemas.default import Post, LimitedResponse
from ..schemas.email import Email, EmailMessageSchema
from ..schemas.thread import ThreadMessageSchema, ThreadGrouped
from ..utils.data_parser import parse_email_text
from ..utils.task import process_emails
from ..utils.text_anonymizer.core import unfuck_with_or_without_braces

router = APIRouter(
    prefix="",
    tags=["Threads"],
    responses={},
)

logger = logging.getLogger("m2k")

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
    if enriched_threads:
        logger.info(enriched_threads[0].model_dump())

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
    return next(iter(await get_threads(db, [thread_id])))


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
        if t.metadata_ and "_llm_project" in t.metadata_:
            projects.add(t.metadata_["_llm_project"])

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
        EmailThread.metadata_["_llm_project"].as_string() == project_name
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
        if t.metadata_ and "_llm_deadlines" in t.metadata_
    ]

    if not with_deadlines:
        return None

    # convert ISO string → datetime
    from datetime import datetime
    with_deadlines.sort(
        key=lambda x: min(
            datetime.fromisoformat(d) for d in x.metadata_["_llm_deadlines"]
        )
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
        if t.metadata_ and "_llm_decision" in t.metadata_
    ]

    if not with_decisions:
        return None

    from datetime import datetime
    with_decisions.sort(
        key=lambda x: datetime.fromisoformat(
            x.metadata_["_llm_decision"]["decision_date"]
        )
    )

    closest = with_decisions[0]

    grouped = await get_threads(db, [closest.id])
    return grouped[0]


@router.get(
    "/grouped/categories",
    tags=[],
    response_model=list[str],
    summary="Get all possible categories",
)
async def get_grouped_by_categories(
        group_by: Optional[SearchBy] = Query(default=None),
        group_search: Optional[str] = Query(default=None),
        db: AsyncSession = Depends(get_db)
):
    query = select(EmailThread)
    # Resolve the dynamic column
    if group_by is not None and group_search is not None:
        query = query.where(EmailThread.__mapper__.c[group_by].ilike(group_search))

    threads = await db.scalars(query)
    threads = threads.all()

    categories = set()

    for t in threads:
        categories.update(t.metadata_.keys() if t.metadata_ is not None else "")

    cat_map = {
          "_llm_deadlines": "deadlines",
          "_llm_decisions": "decisions",
          "_llm_tasks": "tasks",
          "_llm_requirements": "requirements",
        }

    return [cat_map.get(c) for c in categories if c in cat_map]


from typing import Optional, Any

# ... (existing imports)

# @router.get(
#     "/grouped",
#     tags=[],
#     response_model=list[Any],
#     summary="Get all threads grouped by a field (SearchBy)",
# )
# async def get_grouped_by(
#         group_by: Optional[SearchBy] = Query(default=None),
#         group_search: Optional[str] = Query(default=None),
#         search_by: Optional[str] = Query(default=None),
#         db: AsyncSession = Depends(get_db)
# ):
#     query = select(EmailThread)
#     # Resolve the dynamic column
#     if group_by is not None and group_search is not None:
#         query = query.where(EmailThread.__mapper__.c[group_by].ilike(group_search))
#
#     # Query all threads with that field (even None)
#     threads = await db.scalars(query)
#     threads = threads.all()
#
#     groups = list()
#
#     cat_map = {
#         "deadlines": "_llm_deadlines" ,
#         "decisions": "_llm_decisions" ,
#         "tasks": "_llm_tasks" ,
#         "requirements": "_llm_requirements" ,
#     }
#
#     anonymization_map = await db.scalars(
#         select(AnonymizerMapping)
#     )
#     anonymization_map = {obj.entity: obj.name for obj in anonymization_map}
#
#     for t in threads:
#         if t.metadata_ is not None:
#             key = cat_map[search_by]
#             if key in t.metadata_:
#                 string = str(t.metadata_[key])
#                 unfucked_string = unfuck_with_or_without_braces(string, anonymization_map)
#                 # Attempt to parse stringified Python objects (e.g. "['a', 'b']")
#                 if isinstance(unfucked_string, str):
#                     try:
#                         stripped = unfucked_string.strip()
#                         if (stripped.startswith('[') and stripped.endswith(']')) or \
#                            (stripped.startswith('{') and stripped.endswith('}')):
#                             unfucked_string = ast.literal_eval(unfucked_string)
#                     except (ValueError, SyntaxError):
#                         pass
#                 groups.append(unfucked_string)
#
#     return groups


@router.get(
    "/grouped",
    tags=[],
    response_model=list[ThreadGrouped],
    summary="Get all threads grouped by a field (SearchBy) v2",
)
async def get_grouped_by_v2(
        group_by: Optional[SearchBy] = Query(default=None),
        group_search: Optional[str] = Query(default=None),
        search_by: Optional[str] = Query(default=None),
        db: AsyncSession = Depends(get_db)
):
    query = select(EmailThread)
    # Resolve the dynamic column
    if group_by is not None and group_search is not None:
        query = query.where(EmailThread.__mapper__.c[group_by].ilike(group_search))

    # Query all threads with that field (even None)
    threads = await db.scalars(query)
    threads = threads.all()

    cat_map = {
        "deadlines": "_llm_deadlines" ,
        "decisions": "_llm_decisions" ,
        "tasks": "_llm_tasks" ,
        "requirements": "_llm_requirements" ,
    }

    if search_by not in cat_map:
        return []

    anonymization_map = await db.scalars(
        select(AnonymizerMapping)
    )
    anonymization_map = {obj.entity: obj.name for obj in anonymization_map}

    new_threads: list[ThreadGrouped] = list()

    for t in threads:
        if t.metadata_ is not None:
            key = cat_map[search_by]
            if key in t.metadata_:
                string = str(t.metadata_[key])
                unfucked_string = unfuck_with_or_without_braces(string, anonymization_map)
                # Attempt to parse stringified Python objects (e.g. "['a', 'b']")
                if isinstance(unfucked_string, str):
                    try:
                        stripped = unfucked_string.strip()
                        if (stripped.startswith('[') and stripped.endswith(']')) or \
                           (stripped.startswith('{') and stripped.endswith('}')):
                            unfucked_string = ast.literal_eval(unfucked_string)
                    except (ValueError, SyntaxError):
                        pass
                new_threads.append(
                    ThreadGrouped(
                        thread_id=t.id,
                        content=unfucked_string
                    )
                )

    return new_threads
