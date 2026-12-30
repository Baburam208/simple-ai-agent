"""
from functools import lru_cache

from dotenv import load_dotenv
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Loads .env into os.environ. Langfuse reads its keys directly from
# environment variables, so this call is needed.
load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # SecretStr hides values when printed/logged: prints '**********'
    openai_api_key: SecretStr
    openai_model: str = "gpt-4o-mini"
    serper_api_key: SecretStr

    # Langfuse (read from env by the SDK; declared here so startup fails fast if missing)
    langfuse_public_key: SecretStr
    langfuse_secret_key: SecretStr
    langfuse_host: str = "https://cloud.langfuse.com"


@lru_cache
def get_settings() -> Settings:
    return Settings()
"""

from functools import lru_cache
from typing import Literal

from dotenv import load_dotenv
from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Loads .env into os.environ (Langfuse reads its keys from there).
load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- LLM provider switch ---
    llm_provider: Literal["ollama", "openai"] = "ollama"

    # Ollama (local)
    ollama_model: str = "llama3.1:8b"
    ollama_base_url: str = "http://localhost:11434"

    # OpenAI (cloud) - only required when llm_provider == "openai"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4o-mini"

    # Tools
    serper_api_key: SecretStr

    # Langfuse
    langfuse_public_key: SecretStr
    langfuse_secret_key: SecretStr
    langfuse_host: str = "https://cloud.langfuse.com"

    @model_validator(mode="after")
    def check_provider_credentials(self):
        # Fail fast: choosing OpenAI without a key should stop startup
        if self.llm_provider == "openai" and not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()

