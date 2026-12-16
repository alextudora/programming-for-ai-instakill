from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.moderation import (
    InvalidLLMResponse,
    LLMClient,
    LLMUnavailable,
    check_spam as check_spam_service,
    rewrite_post,
)

router = APIRouter(tags=["Moderation"])


class TextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)


@router.post("/funnyfy")
def funnyfy(request: TextRequest):
    from app import main

    llm = main.llm_client
    if llm is None:
        llm = LLMClient()
    try:
        return rewrite_post(request.text, llm)
    except LLMUnavailable:
        raise HTTPException(status_code=503, detail="Local LLM is unavailable")
    except Exception:
        raise HTTPException(status_code=502, detail="Local LLM did not return a valid rewrite")


@router.post("/moderation/check")
def check_text(request: TextRequest):
    from app import main

    return check_spam_service(request.text, main.classifier_filter, main.llm_client)
