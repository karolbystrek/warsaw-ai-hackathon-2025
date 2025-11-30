"""Chat API endpoints - połączenie z frontendem"""
from itertools import groupby
from operator import attrgetter

from fastapi import APIRouter, HTTPException, Depends
from typing import Union
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import EmailMessage, AnonymizerMapping
from ..repos.thread_repo import get_threads
from ..schemas.chat import ChatRequest, ChatResponse, ChatErrorResponse, ThreadResponse
from ..schemas.email import EmailMessageSchema
from ..schemas.thread import ThreadMessageSchema
from ..services.rag_service import RAGService
from ..database import get_db
from ..utils.text_anonymizer import anonymize
from ..utils.text_anonymizer.core import unfuck_with_or_without_braces

router = APIRouter(prefix="/chat", tags=["chat"])


def get_rag_service(db: AsyncSession = Depends(get_db)) -> RAGService:
    """Dependency injection dla RAGService z database session"""
    return RAGService(db_session=db)


@router.post(
    "/ask",
    response_model=Union[ChatResponse, ChatErrorResponse],
    summary="Zadaj pytanie systemowi RAG",
    description="Endpoint przyjmuje pytanie użytkownika i zwraca odpowiedź wygenerowaną przez Bielika wraz z cytatami ze źródeł."
)
async def ask_question(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service),
    db: AsyncSession = Depends(get_db)
):
    """
    Główny endpoint dla chatu.
    
    **Flow:**
    1. Frontend wysyła pytanie użytkownika
    2. Backend wyszukuje podobne emaile w Pinecone
    3. Bielik generuje odpowiedź na podstawie kontekstu
    4. Odpowiedź z cytatami wraca do frontendu
    """
    try:
        # Konwertuj ConversationMessage na Dict dla RAG Service
        # Przekazujemy WSZYSTKO: role, content, citations, threads
        # Bielik będzie miał pełny kontekst z poprzednich odpowiedzi
        conversation_history = []
        for msg in request.conversation_history:
            history_entry = {
                "role": msg.role,
                "content": msg.content
            }
            
            # Jeśli to odpowiedź asystenta z cytatami, dodaj je do contentu
            if msg.role == "assistant" and msg.citations:
                citations_text = "\n\n[CYTATY Z POPRZEDNIEJ ODPOWIEDZI]:\n"
                for i, citation in enumerate(msg.citations, 1):
                    citations_text += f"\n{i}. Źródło: {citation.source_file} (Thread #{citation.thread_id})\n"
                    citations_text += f"   Cytat: \"{citation.exact_quote}\"\n"
                    citations_text += f"   Wyjaśnienie: {citation.explanation}\n"
                
                history_entry["content"] = msg.content + citations_text
            
            conversation_history.append(history_entry)

        # Fuck question
        anonymization_map = await db.scalars(
            select(AnonymizerMapping)
        )
        anonymized_text = request.question
        anonymization_map = {obj.entity: obj.name for obj in anonymization_map}
        for placeholder, original in anonymization_map.items():
            # Skip non-placeholder keys (like _llm_summary, _llm_client, etc.)
            if not isinstance(placeholder, str) or not placeholder.startswith("[ENTITY_"):
                continue
            # Skip if original is not a string (safety check)
            if not isinstance(original, str):
                continue
            anonymized_text = anonymized_text.replace(placeholder, original)
        request.question = anonymized_text
        
        print(f"[Chat] Otrzymano pytanie: '{request.question}'")
        print(f"[Chat] Historia konwersacji: {len(conversation_history)} wiadomości (z cytatami)")
        
        # Wywołaj RAG z historią konwersacji
        result = await rag_service.ask(request.question, conversation_history)
        
        if result is None:
            return ChatErrorResponse(
                success=False,
                error="Nie znaleziono odpowiedzi. Spróbuj przeformułować pytanie."
            )
        
        # Przekształć RAGResponse na ChatResponse
        return ChatResponse(
            answer=unfuck_with_or_without_braces(result.answer_text, anonymization_map),
            citations=[
                {
                    "source_file": c.source_file,
                    "thread_id": c.thread_id,
                    "exact_quote": unfuck_with_or_without_braces(c.exact_quote, anonymization_map),
                    "explanation": unfuck_with_or_without_braces(c.explanation, anonymization_map)
                }
                for c in result.citations
            ],
            threads=await get_threads(db, [int(tid) for tid in result.thread_ids if tid.isdigit()]),  # Lista unikalnych thread_ids z kontekstu
            success=True
        )
        
    except Exception as e:
        print(f"Błąd w /chat/ask: {e}")
        
        return ChatErrorResponse(
            success=False,
            error=f"Wystąpił błąd serwera: {str(e)}"
        )


@router.get(
    "/health",
    summary="Sprawdź czy serwis RAG działa"
)
async def health_check(rag_service: RAGService = Depends(get_rag_service)):
    """Sprawdza czy serwis RAG jest gotowy do pracy"""
    try:
        _ = rag_service.index.describe_index_stats()
        
        return {
            "status": "ok",
            "pinecone": "connected",
            "openai": "available",
            "cyfronet": "available"
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Serwis niedostępny: {str(e)}")


@router.get(
    "/threads/{thread_id}",
    response_model=ThreadResponse,
    summary="Pobierz pełny wątek emailowy",
    description="Zwraca pełne dane wątku emailowego (metadata + treść) po thread_id"
)
async def get_thread(
    thread_id: str,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Pobiera szczegóły wątku emailowego.
    
    **Użycie:**
    - Frontend otrzymuje `thread_ids` w odpowiedzi z `/chat/ask`
    - Klikając na cytat, może pobrać pełny wątek tym endpointem
    - Wyświetla pełną konwersację emailową użytkownikowi
    
    Args:
        thread_id: ID wątku (nazwa pliku bez .json, np. "ATS-HRCLOUD-MVP-001")
    
    Returns:
        ThreadResponse z metadanymi i treścią wątku
    """
    try:
        thread_data = await rag_service.get_thread(thread_id)
        
        if thread_data is None:
            raise HTTPException(
                status_code=404,
                detail=f"Wątek '{thread_id}' nie został znaleziony"
            )
        
        return ThreadResponse(
            thread_id=thread_data.get('thread_id', thread_id),
            source_file=thread_data.get('source_file', f"{thread_id}.json"),
            metadata=thread_data.get('metadata', {}),
            original_data=thread_data.get('original_data', {}),
            success=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Błąd pobierania wątku: {str(e)}"
        )
