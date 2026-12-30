import logging
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from langchain_core.messages import AIMessage, HumanMessage

from app.api.schemas import ChatRequest, ChatResponse
from app.observability.langfuse_client import get_langfuse_handler

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.post("/chat", response_model=ChatResponse)
async def chat(body: ChatRequest, request: Request):
    graph = request.app.state.graph
    session_id = body.session_id or str(uuid4())

    config = {
        "configurable": {"thread_id": session_id},   # conversation memory key
        "callbacks": [get_langfuse_handler()],       # send traces to Langfuse
        "metadata": {"langfuse_session_id": session_id},
        "recursion_limit": 10,                       # stop runaway tool loops
    }

    try:
        result = await graph.ainvoke(
            {"messages": [HumanMessage(content=body.message)]}, config=config
        )
    except Exception:
        logger.exception("Agent failed")
        raise HTTPException(status_code=500, detail="The agent failed to respond.")

    messages = result["messages"]

    # Collect tools used during THIS turn (after the latest human message)
    last_human = max(i for i, m in enumerate(messages) if isinstance(m, HumanMessage))
    tools_used = [
        call["name"]
        for m in messages[last_human:]
        if isinstance(m, AIMessage)
        for call in m.tool_calls
    ]

    return ChatResponse(
        answer=messages[-1].content, session_id=session_id, tools_used=tools_used
    )
