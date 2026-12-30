from langfuse.langchain import CallbackHandler


def get_langfuse_handler() -> CallbackHandler:
    """Create a handler that sends every LLM call and tool call to Langfuse.
    Credentials are read from LANGFUSE_* environment variables."""
    return CallbackHandler()
