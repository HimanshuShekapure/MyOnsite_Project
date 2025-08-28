from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Literal


class Settings(BaseSettings):
    # Environment
    environment: Literal["dev", "staging", "prod"] = Field("dev")

    # Service
    service_host: str = Field("0.0.0.0")
    service_port: int = Field(8000)

    # Providers (hot-swappable via env)
    ocr_provider: str = Field("tesseract")  # tesseract|aws|azure|gcp
    ner_provider: str = Field("spacy")  # spacy|hf|openai
    layout_provider: str = Field("none")  # layoutlm|donut|none
    spacy_model: str = Field("en_core_web_sm")
    tesseract_cmd: str | None = Field(None, description="Path to tesseract executable if not on PATH")

    # Storage backends
    storage_backend: str = Field("local")  # local|s3|gcs|azure
    local_storage_root: str = Field("./data")

    # Messaging / compute
    messaging_backend: str = Field("none")  # kafka|pulsar|none
    compute_backend: str = Field("local")  # ray|spark|dask|local
    kafka_bootstrap: str = Field("localhost:9092")
    kafka_topic: str = Field("aidoc-jobs")
    redis_url: str = Field("redis://localhost:6379/0")

    # Performance
    priority_timeout_ms: int = Field(1000)
    default_timeout_ms: int = Field(10000)

    class Config:
        env_prefix = "AIDOC_"
        case_sensitive = False


settings = Settings()


