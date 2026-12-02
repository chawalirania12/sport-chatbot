from datetime import datetime
from pymongo import TEXT, ASCENDING
from backend.database.mongodb_client import mongo_client
from backend.config.settings import settings


def setup_collections():
    db = mongo_client.db

    # Exercises
    exercises = db[settings.COLLECTION_EXERCISES]
    try:
        exercises.create_index([("name", TEXT), ("muscles", TEXT)])
        exercises.create_index([("category", ASCENDING)])
    except Exception:
        pass

    # Chat History
    chat = db[settings.COLLECTION_CHAT_HISTORY]
    try:
        chat.create_index([("session_id", ASCENDING)])
        chat.create_index([("created_at", ASCENDING)])
    except Exception:
        pass

    # Sessions
    sessions = db[settings.COLLECTION_SESSIONS]
    try:
        sessions.create_index([("goal", ASCENDING)])
    except Exception:
        pass

    print("✅ Collections MongoDB prêtes")


def chat_message_schema(
    session_id: str,
    user_id: str,
    role: str,
    content: str,
    metadata: dict = None
) -> dict:
    return {
        "session_id": session_id,
        "user_id": user_id,
        "role": role,
        "content": content,
        "metadata": metadata or {},
        "created_at": datetime.utcnow()
    }