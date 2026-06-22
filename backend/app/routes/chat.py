"""Ask-the-codebase chat, grounded in Orbit retrieval."""
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from ..database import get_db
from ..schemas import ChatRequest, ChatResponse, Citation
from ..services.llm_service import LLMService
from ..services.onboarding_service import _citations
from ..services.orbit_client import OrbitClient, OrbitError

router = APIRouter(prefix="/chat", tags=["chat"])

SUGGESTED_QUESTIONS = [
    "Where should I start reading the code?",
    "Which files are the riskiest to change?",
    "Who owns the core module?",
    "What are the module dependencies?",
    "How do I run this locally?",
    "What recent merge requests touched the money path?",
]

_REFUSAL_PREFIX = "i don't have enough orbit context"


@router.get("/suggestions", response_model=list[str])
async def suggestions() -> list[str]:
    return SUGGESTED_QUESTIONS


@router.post("", response_model=ChatResponse)
async def ask(req: ChatRequest) -> ChatResponse:
    if not req.question.strip():
        raise HTTPException(status_code=422, detail="Question is required.")

    session_id = req.session_id or str(uuid.uuid4())
    orbit = OrbitClient()
    try:
        context = await orbit.fetch_context_bundle(req.target.strip())
    except OrbitError as exc:
        # No grounding context -> refuse rather than hallucinate.
        return ChatResponse(
            session_id=session_id,
            answer=f"I can't answer without Orbit context. {exc} "
                   "Check that Orbit is enabled and indexed for this target.",
            grounded=False,
            refused=True,
            citations=[],
            suggested_questions=SUGGESTED_QUESTIONS,
        )

    answer = await LLMService().answer_question(req.target.strip(), req.question, context)
    refused = answer.strip().lower().startswith(_REFUSAL_PREFIX)
    citations: list[Citation] = [] if refused else _citations(context)[:6]

    await _persist_messages(session_id, req, answer, refused, citations)

    return ChatResponse(
        session_id=session_id,
        answer=answer,
        grounded=not refused,
        refused=refused,
        citations=citations,
        suggested_questions=SUGGESTED_QUESTIONS,
    )


async def _persist_messages(session_id, req, answer, refused, citations) -> None:
    now = datetime.now(timezone.utc)
    await get_db().chat_messages.insert_many([
        {"session_id": session_id, "target": req.target, "role": "user",
         "content": req.question, "created_at": now},
        {"session_id": session_id, "target": req.target, "role": "assistant",
         "content": answer, "refused": refused,
         "citations": [c.model_dump() for c in citations], "created_at": now},
    ])
