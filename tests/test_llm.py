from app.core.config import Settings


def test_openai_requires_key():
    import pytest

    with pytest.raises(ValueError):
        Settings(
            llm_provider="openai",
            openai_api_key=None,
            serper_api_key="x",
            langfuse_public_key="x",
            langfuse_secret_key="x",
            _env_file=None,
        )
        