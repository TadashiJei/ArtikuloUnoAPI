from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="ARTIKULOUNO_", extra="ignore")

    APP_NAME: str = "ArtikuloUNOAPI"
    API_PREFIX: str = "/api"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    FAISS_INDEX_PATH: str = "data/index/faiss.index"
    DATA_DIR: str = "data"
    CHUNK_MAP_PATH: str = "data/index/chunks.jsonl"
    # RAG Providers and API keys
    RAG_PROVIDER: str = "gemini"  # or "perplexity"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"
    PERPLEXITY_API_KEY: str = ""
    PERPLEXITY_MODEL: str = "llama-3.1-sonar-small-128k-online"
    # Google Custom Search (CSE)
    GOOGLE_CSE_CX: str = ""
    GOOGLE_CSE_API_KEY: str = ""
    # Vector backend selection: 'faiss' (default) or 'pgvector' (future option)
    VECTOR_BACKEND: str = "faiss"
    # Optional Postgres connection (for future pgvector backend)
    PG_HOST: str = "localhost"
    PG_PORT: int = 5432
    PG_DB: str = "artikulu"
    PG_USER: str = "artikulu"
    PG_PASSWORD: str = "artikulu"


settings = Settings()
