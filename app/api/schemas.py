from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str | None = Field(
        default=None, description="Reuse to continue a conversation"
    )


class ChatResponse(BaseModel):
    answer: str
    session_id: str
    tools_used: list[str]
    