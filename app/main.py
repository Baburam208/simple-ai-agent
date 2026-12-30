import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from langfuse import get_client

from app.agent.graph import build_graph
from app.api.routes import router
from app.core.config import get_settings

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_settings()                    # fail fast if any key is missing
    app.state.graph = build_graph()   # build the agent once at startup
    yield
    get_client().flush()              # send any pending traces before exit


app = FastAPI(title="LLM Agent API", lifespan=lifespan)
app.include_router(router)
