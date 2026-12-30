from langchain_core.language_models.chat_models import BaseChatModel

from app.core.config import get_settings


def get_llm() -> BaseChatModel:
    """Return the chat model selected by LLM_PROVIDER in .env.

    Imports are inside the branches so you only need the package
    for the provider you actually use.
    """
    settings = get_settings()

    if settings.llm_provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=0,
        )

    if settings.llm_provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,  # SecretStr is accepted directly
            temperature=0,
        )

    raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")
