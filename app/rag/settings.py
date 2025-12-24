from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str | None = None
    openai_model: str = "gpt-5"
    openai_embedding_model: str = "text-embedding-3-small"

    chunk_size: int = 800
    chunk_overlap: int = 120

    vespa_endpoint: str = "http://localhost:8081"
    vespa_tenant: str = "default"
    vespa_application: str = "rag-demo"
    vespa_instance: str = "default"
    vespa_namespace: str = "default"
    vespa_schema: str = "chunk"
    vespa_api_key: str | None = None
    vespa_cert_path: str | None = None
    vespa_key_path: str | None = None

    # derived
    @property
    def mode(self) -> str:
        return "openai" if self.openai_api_key else "mock"

settings = Settings()  # singleton
