from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    # ── Groq ──────────────────────────────────────────────
    GROQ_API_KEY: str
    GROQ_MODEL: str = "llama-3.1-8b-instant"  # ← Modèle actuel

    # ── MongoDB ───────────────────────────────────────────
    MONGODB_URI: str = "mongodb://localhost:27017/"
    MONGODB_DB_NAME: str = "sport_chatbot"

    # ── Collections ───────────────────────────────────────
    COLLECTION_EXERCISES: str = "exercises"
    COLLECTION_SESSIONS: str = "sessions"
    COLLECTION_CHAT_HISTORY: str = "chat_history"
    COLLECTION_USERS: str = "users"

    # ── YouTube ───────────────────────────────────────────
    YOUTUBE_API_KEY: str = ""

    # ── Embeddings ────────────────────────────────────────
    EMBEDDING_MODEL: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    VECTOR_DIMENSION: int = 384

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()