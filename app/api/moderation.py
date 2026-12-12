from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.moderation import LLMUnavailable, InvalidLLMResponse, measure_check

router = APIRouter(tags=["Moderation"])


class TextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)


@router.post("/funnyfy")
def funnyfy(request: TextRequest):
    from app.main import llm_client
    if llm_client is None:
        from app.services.moderation import LLMClient
        llm = LLMClient()
    else:
        llm = llm_client
    try:
        suggestion = llm.rewrite(request.text)
    except LLMUnavailable:
        raise HTTPException(status_code=503, detail="Local LLM is unavailable")
    except Exception:
        raise HTTPException(status_code=502, detail="Local LLM did not return a valid rewrite")
    return {"original": request.text, "rewritten": suggestion.rewritten_text,
            "style": suggestion.style, "model": getattr(llm, "model", "injected")}


@router.post("/moderation/check")
def check_text(request: TextRequest):
    from app.main import classifier_filter, llm_client
    from app.services.moderation import ClassifierFilter, LLMClient
    classifier = classifier_filter or ClassifierFilter()
    llm = llm_client or LLMClient()
    return {"classifier": measure_check(classifier, request.text),
            "llm": measure_check(llm, request.text)}
