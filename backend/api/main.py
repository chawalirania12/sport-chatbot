from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uuid

from backend.config.settings import settings
from backend.database.mongodb_client import mongo_client
from backend.database.collections import setup_collections
from backend.rag.data_loader import load_exercises_to_mongodb, load_session_plans
from backend.agent.sport_agent import SportChatbotAgent

app = FastAPI(title="Sport Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = SportChatbotAgent()


class UserProfile(BaseModel):
    niveau: str = "débutant"
    objectifs: List[str] = []
    blessures: str = ""


class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    user_id: Optional[str] = None
    message: str
    user_profile: Optional[UserProfile] = None


class StepInfo(BaseModel):
    tool: str
    input: str
    output: str


class ChatResponse(BaseModel):
    text: str
    session_id: str
    videos: List[dict] = []
    exercises: List[dict] = []
    safety_tips: List[str] = []
    steps: List[dict] = []  # ← Étapes de raisonnement


@app.on_event("startup")
async def startup():
    print("🚀 Démarrage du serveur...")
    mongo_client.connect()
    setup_collections()
    load_exercises_to_mongodb()
    load_session_plans()
    print("✅ Serveur prêt !")


@app.on_event("shutdown")
async def shutdown():
    mongo_client.close()


@app.get("/health")
async def health():
    return {"status": "ok", "database": "MongoDB", "llm": "Groq"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    print(f"📨 Message reçu : {request.message}")

    session_id = request.session_id or str(uuid.uuid4())
    user_id = request.user_id or "anonymous"

    profile = {}
    if request.user_profile:
        profile = request.user_profile.model_dump()

    response = agent.chat_with_steps(
        message=request.message,
        session_id=session_id,
        user_id=user_id,
        user_profile=profile
    )

    print(f"✅ Réponse : {response['text'][:80]}...")
    return ChatResponse(**response)


@app.get("/history/{session_id}")
async def get_history(session_id: str):
    collection = mongo_client.get_collection(settings.COLLECTION_CHAT_HISTORY)
    messages = list(
        collection.find(
            {"session_id": session_id},
            {"_id": 0}
        ).sort("created_at", 1)
    )
    return {"session_id": session_id, "messages": messages}