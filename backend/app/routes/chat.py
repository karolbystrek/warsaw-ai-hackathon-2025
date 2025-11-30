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
from ..schemas.chat import ChatRequest, ChatResponse, ChatErrorResponse, ThreadResponse, ProjectSummaryRequest, ProjectSummaryResponse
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


@router.post(
    "/project-summary",
    response_model=ProjectSummaryResponse,
    summary="Generuj podsumowanie projektu",
    description="Analizuje wszystkie wątki w projekcie i generuje podsumowanie oraz następne kroki"
)
async def generate_project_summary(
    request: ProjectSummaryRequest,
    rag_service: RAGService = Depends(get_rag_service),
    db: AsyncSession = Depends(get_db)
):
    """
    Generuje podsumowanie projektu na podstawie wszystkich jego wątków.
    
    **Flow:**
    1. Frontend wysyła nazwę projektu
    2. Backend pobiera wszystkie wątki dla tego projektu
    3. Agreguje metadata (deadlines, tasks, decisions, participants)
    4. Wysyła do LLM z promptem o podsumowanie i następne kroki
    5. Zwraca strukturyzowane podsumowanie
    """
    try:
        from ..models.thread import EmailThread
        import ast
        import json
        
        print(f"[ProjectSummary] Generowanie podsumowania dla projektu: '{request.project_name}'")
        
        # Pobierz wszystkie wątki dla tego projektu
        query = select(EmailThread).where(
            EmailThread.metadata_["_llm_project"].as_string() == request.project_name
        )
        
        threads = await db.scalars(query)
        threads = threads.all()
        
        if not threads:
            raise HTTPException(
                status_code=404,
                detail=f"Nie znaleziono wątków dla projektu '{request.project_name}'"
            )
        
        # Pobierz mapowanie anonimizacji
        anonymization_map = await db.scalars(select(AnonymizerMapping))
        anonymization_map = {obj.entity: obj.name for obj in anonymization_map}
        
        # Agreguj metadata z wszystkich wątków
        all_deadlines = []
        all_tasks = []
        all_decisions = []
        all_participants = set()
        all_requirements = []
        all_categories = set()
        thread_summaries = []
        
        for thread in threads:
            if not thread.metadata_:
                continue
                
            # Dodaj podsumowanie wątku
            if "_llm_summary" in thread.metadata_:
                summary = unfuck_with_or_without_braces(thread.metadata_["_llm_summary"], anonymization_map)
                thread_summaries.append({
                    "thread_id": thread.id,
                    "summary": summary,
                    "started_at": thread.started_at.isoformat() if thread.started_at else None,
                    "last_message_at": thread.last_message_at.isoformat() if thread.last_message_at else None
                })
            
            # Kategoria
            if "_llm_category" in thread.metadata_:
                category = unfuck_with_or_without_braces(thread.metadata_["_llm_category"], anonymization_map)
                all_categories.add(category)
            
            # Deadlines
            if "_llm_deadlines" in thread.metadata_:
                try:
                    deadlines_str = thread.metadata_["_llm_deadlines"]
                    deadlines_list = ast.literal_eval(deadlines_str) if isinstance(deadlines_str, str) else deadlines_str
                    for d in deadlines_list:
                        if isinstance(d, dict):
                            all_deadlines.append({
                                "date": d.get("date"),
                                "description": unfuck_with_or_without_braces(d.get("description", ""), anonymization_map),
                                "thread_id": thread.id
                            })
                except (ValueError, SyntaxError) as e:
                    print(f"Error parsing deadlines: {e}")
            
            # Tasks
            if "_llm_tasks" in thread.metadata_:
                try:
                    tasks_str = thread.metadata_["_llm_tasks"]
                    tasks_list = ast.literal_eval(tasks_str) if isinstance(tasks_str, str) else tasks_str
                    for t in tasks_list:
                        if isinstance(t, dict):
                            all_tasks.append({
                                "task": unfuck_with_or_without_braces(t.get("task", ""), anonymization_map),
                                "owner": unfuck_with_or_without_braces(t.get("owner", ""), anonymization_map),
                                "due": t.get("due"),
                                "status": t.get("status"),
                                "thread_id": thread.id
                            })
                except (ValueError, SyntaxError) as e:
                    print(f"Error parsing tasks: {e}")
            
            # Decisions
            if "_llm_decisions" in thread.metadata_:
                try:
                    decisions_str = thread.metadata_["_llm_decisions"]
                    decisions_list = ast.literal_eval(decisions_str) if isinstance(decisions_str, str) else decisions_str
                    for d in decisions_list:
                        if isinstance(d, dict):
                            all_decisions.append({
                                "decision": unfuck_with_or_without_braces(d.get("decision", ""), anonymization_map),
                                "by": unfuck_with_or_without_braces(d.get("by", ""), anonymization_map),
                                "date": d.get("date"),
                                "thread_id": thread.id
                            })
                except (ValueError, SyntaxError) as e:
                    print(f"Error parsing decisions: {e}")
            
            # Participants
            if "_llm_participants" in thread.metadata_:
                try:
                    participants_str = thread.metadata_["_llm_participants"]
                    participants_list = ast.literal_eval(participants_str) if isinstance(participants_str, str) else participants_str
                    for p in participants_list:
                        unfucked_p = unfuck_with_or_without_braces(p, anonymization_map)
                        all_participants.add(unfucked_p)
                except (ValueError, SyntaxError) as e:
                    print(f"Error parsing participants: {e}")
            
            # Requirements
            if "_llm_requirements" in thread.metadata_:
                try:
                    requirements_str = thread.metadata_["_llm_requirements"]
                    requirements_list = ast.literal_eval(requirements_str) if isinstance(requirements_str, str) else requirements_str
                    for r in requirements_list:
                        unfucked_r = unfuck_with_or_without_braces(r, anonymization_map)
                        all_requirements.append({
                            "requirement": unfucked_r,
                            "thread_id": thread.id
                        })
                except (ValueError, SyntaxError) as e:
                    print(f"Error parsing requirements: {e}")
        
        # Sortuj deadlines po dacie
        all_deadlines = sorted(
            [d for d in all_deadlines if d.get("date")],
            key=lambda x: x["date"]
        )
        
        # Przygotuj dane dla LLM
        project_data = {
            "project_name": request.project_name,
            "threads_count": len(threads),
            "categories": list(all_categories),
            "participants": sorted(list(all_participants)),
            "deadlines": all_deadlines,
            "tasks": all_tasks,
            "decisions": all_decisions,
            "requirements": all_requirements,
            "thread_summaries": thread_summaries
        }
        
        # Przygotuj prompt dla LLM
        prompt = f"""Jesteś analitykiem projektowym w firmie software house. Otrzymałeś dane z {len(threads)} wątków emailowych dotyczących projektu "{request.project_name}".

DANE PROJEKTU:
{json.dumps(project_data, indent=2, ensure_ascii=False)}

Twoim zadaniem jest:
1. PODSUMOWANIE PROJEKTU (2-3 akapity):
   - O czym jest ten projekt?
   - Jaki jest jego obecny stan?
   - Kto bierze w nim udział?
   - Jakie są główne wymagania klienta?

2. NASTĘPNE KROKI (lista punktowana):
   - Co należy zrobić w najbliższym czasie?
   - Jakie są najbliższe deadlines?
   - Jakie zadania są w toku?
   - Co wymaga uwagi/priorytetyzacji?

WAŻNE:
- Pisz po polsku
- Bądź konkretny i merytoryczny
- Uwzględnij wszystkie istotne informacje z danych
- Sortuj następne kroki według pilności

Odpowiedź zwróć w formacie JSON:
{{
  "summary": "szczegółowe podsumowanie...",
  "next_actions": "lista następnych kroków..."
}}"""

        # Wywołaj LLM (używamy Bielika z RAG service)
        from openai import AsyncOpenAI
        from ..config import settings
        
        client = AsyncOpenAI(
            api_key=settings.cyfronet_api_key,
            base_url="https://llmlab.plgrid.pl/api/v1"
        )
        
        print("[ProjectSummary] Wysyłam zapytanie do Bielika...")
        
        response = await client.chat.completions.create(
            model="speakleash/Bielik-11B-v2.6-Instruct",
            messages=[
                {"role": "system", "content": "Jesteś pomocnym analitykiem projektowym. Zawsze odpowiadasz w formacie JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=2000
        )
        
        llm_response = response.choices[0].message.content
        print(f"[ProjectSummary] Otrzymano odpowiedź od Bielika")
        
        # Sprawdź czy LLM zwrócił treść
        if not llm_response:
            raise ValueError("LLM nie zwrócił żadnej treści")
        
        # Parse JSON response
        summary: str = "Brak podsumowania"
        next_actions: str = "Brak zdefiniowanych następnych kroków"
        
        try:
            # Wytnij JSON z odpowiedzi (czasami LLM dodaje ```json ... ```)
            if "```json" in llm_response:
                llm_response = llm_response.split("```json")[1].split("```")[0].strip()
            elif "```" in llm_response:
                llm_response = llm_response.split("```")[1].split("```")[0].strip()
            
            result = json.loads(llm_response)
            summary_raw = result.get("summary", "Brak podsumowania")
            next_actions_raw = result.get("next_actions", "Brak zdefiniowanych następnych kroków")
            
            # Obsłuż przypadek gdy LLM zwróci listę zamiast stringa dla summary
            if isinstance(summary_raw, list):
                summary = "\n\n".join(str(s) for s in summary_raw)
            else:
                summary = str(summary_raw)
            
            # Obsłuż przypadek gdy LLM zwróci listę zamiast stringa dla next_actions
            if isinstance(next_actions_raw, list):
                # Konwertuj listę na sformatowany string z numeracją
                next_actions = "\n".join([f"{i+1}. {action}" for i, action in enumerate(next_actions_raw)])
            else:
                next_actions = str(next_actions_raw)
                
        except json.JSONDecodeError:
            # Jeśli nie udało się sparsować JSON, użyj surowej odpowiedzi
            summary = llm_response if llm_response else "Brak podsumowania"
            next_actions = "Nie udało się wygenerować listy następnych kroków"
        
        return ProjectSummaryResponse(
            project_name=request.project_name,
            summary=summary,
            next_actions=next_actions,
            threads_analyzed=len(threads),
            metadata=project_data,
            success=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ProjectSummary] Błąd: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Błąd generowania podsumowania: {str(e)}"
        )
