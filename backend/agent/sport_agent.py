import logging
import re
from datetime import datetime

from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate

from backend.agent.tools.exercise_tool import exercise_proposer_tool
from backend.agent.tools.rag_tool import rag_sport_tool
from backend.agent.tools.safety_tool import safety_checker_tool
from backend.agent.tools.session_tool import session_builder_tool
from backend.agent.tools.youtube_tool import youtube_search_tool
from backend.config.settings import settings
from backend.database.mongodb_client import mongo_client

logger = logging.getLogger(__name__)


class SportChatbotAgent:

    def __init__(self):
        self.llm = ChatGroq(
            model=settings.GROQ_MODEL,
            temperature=0.3,
            groq_api_key=settings.GROQ_API_KEY,
            max_tokens=2048
        )

        self.tools = [
            rag_sport_tool,
            youtube_search_tool,
            exercise_proposer_tool,
            session_builder_tool,
            safety_checker_tool
        ]

        # ── On n'utilise PAS l'agent ReAct qui boucle ─────
        # ── On utilise le mode LLM direct + outils manuels ─
        self.agent_executor = None

        self.chat_collection = mongo_client.get_collection(
            settings.COLLECTION_CHAT_HISTORY
        )
        print("✅ SportChatbotAgent initialisé (mode LLM direct)")

    def _get_history(self, session_id: str) -> str:
        try:
            messages = list(
                self.chat_collection.find(
                    {"session_id": session_id},
                    {"_id": 0, "role": 1, "content": 1}
                ).sort("created_at", 1).limit(6)
            )
            if not messages:
                return ""
            lines = []
            for msg in messages:
                role = "Adhérant" if msg["role"] == "user" else "Coach IA"
                lines.append(f"{role}: {msg['content'][:300]}")
            return "\n".join(lines)
        except Exception:
            return ""

    def _save_to_mongodb(self, session_id, user_id, user_msg, assistant_msg):
        try:
            self.chat_collection.insert_many([
                {
                    "session_id": session_id,
                    "user_id": user_id,
                    "role": "user",
                    "content": user_msg,
                    "created_at": datetime.utcnow()
                },
                {
                    "session_id": session_id,
                    "user_id": user_id,
                    "role": "assistant",
                    "content": assistant_msg,
                    "created_at": datetime.utcnow()
                }
            ])
        except Exception as e:
            logger.error(f"Erreur MongoDB: {e}")

    def _extract_videos(self, text: str) -> list:
        pattern = r'https://www\.youtube\.com/watch\?v=[\w-]+'
        urls = re.findall(pattern, text)
        return [{"url": url} for url in urls]

    def _run_tools_manually(self, message: str, user_profile: dict) -> tuple:
        """
        Exécuter les outils manuellement selon le type de question
        Retourne (contexte_enrichi, steps)
        """
        msg_lower = message.lower()
        steps = []
        context_parts = []

        # ── Détecter le type de question ──────────────────
        is_exercise = any(w in msg_lower for w in [
            "exercice", "pompe", "push", "squat", "planche",
            "traction", "pull", "deadlift", "burpee", "musculation",
            "comment faire", "technique", "mouvement"
        ])

        is_session = any(w in msg_lower for w in [
            "programme", "séance", "semaine", "plan", "planning",
            "entraînement", "routine", "jours"
        ])

        is_perte_poids = any(w in msg_lower for w in [
            "poids", "mincir", "maigrir", "calories", "brûler",
            "régime", "perte", "perdre"
        ])

        is_injury = any(w in msg_lower for w in [
            "blessure", "douleur", "mal", "prévention",
            "sécurité", "risque", "éviter"
        ])

        # ── 1. Recherche RAG ──────────────────────────────
        try:
            from backend.rag.faiss_store import faiss_store
            results = faiss_store.search(message, top_k=2)
            if results:
                rag_text = "\n".join([
                    f"📌 {r.get('name', '')}: {r.get('technique', '')[:200]}"
                    for r in results
                ])
                context_parts.append(f"Base de connaissances:\n{rag_text}")
                steps.append({
                    "tool": "rag_sport_tool",
                    "input": message,
                    "output": rag_text[:300]
                })
        except Exception as e:
            logger.error(f"Erreur RAG: {e}")

        # ── 2. Créer séance si demandé ────────────────────
        if is_session or is_perte_poids:
            try:
                from backend.agent.tools.session_tool import _generate_plan

                objectif = "perte_poids" if is_perte_poids else "general"
                niveau = user_profile.get("niveau", "débutant")
                plan = _generate_plan(niveau, objectif, 3)
                plan_text = (
                    f"Programme suggéré: {plan['nom_plan']}\n"
                    f"Exercices: {', '.join([e['name'] for e in plan['exercices']])}"
                )
                context_parts.append(f"Programme d'entraînement:\n{plan_text}")
                steps.append({
                    "tool": "session_builder_tool",
                    "input": f"{niveau} {objectif}",
                    "output": plan_text
                })
            except Exception as e:
                logger.error(f"Erreur session tool: {e}")

        # ── 3. Sécurité si blessure mentionnée ───────────
        if is_injury:
            try:
                safety_tips = [
                    "Toujours échauffer 10 min avant",
                    "Arrêter si douleur aiguë",
                    "Progresser graduellement",
                    "Consulter un médecin si douleur persistante"
                ]
                safety_text = "\n".join([f"• {t}" for t in safety_tips])
                context_parts.append(f"Conseils sécurité:\n{safety_text}")
                steps.append({
                    "tool": "safety_checker_tool",
                    "input": message,
                    "output": safety_text
                })
            except Exception as e:
                logger.error(f"Erreur safety tool: {e}")

        return "\n\n".join(context_parts), steps

    def _chat_smart(
        self,
        message: str,
        history: str,
        user_profile: dict
    ) -> tuple:
        """LLM intelligent avec contexte des outils"""

        # Récupérer contexte via outils
        tools_context, steps = self._run_tools_manually(message, user_profile)

        # ── Préparer les sections AVANT le prompt ─────────
        # Profil utilisateur
        if user_profile:
            profile_section = (
                f"Niveau: {user_profile.get('niveau', 'non défini')}\n"
                f"Objectifs: {', '.join(user_profile.get('objectifs', []))}\n"
                f"Blessures: {user_profile.get('blessures', 'aucune')}"
            )
        else:
            profile_section = "Non renseigné"

        # Contexte outils
        if tools_context:
            context_section = f"CONTEXTE ET DONNÉES:\n{tools_context}"
        else:
            context_section = ""

        # Historique
        if history:
            history_section = f"HISTORIQUE:\n{history}"
        else:
            history_section = ""

        # ── Construire le prompt proprement ───────────────
        prompt = f"""Tu es COACH IA, un assistant coach sportif expert et bienveillant.
    Tu réponds UNIQUEMENT aux questions liées au sport, fitness et nutrition sportive.

    PROFIL DE L'ADHÉRANT:
    {profile_section}

    {context_section}

    {history_section}

    QUESTION: {message}

    Donne une réponse COMPLÈTE, STRUCTURÉE et ENCOURAGEANTE avec emojis.
    Inclus toujours:
    - Une réponse directe à la question
    - Des conseils pratiques étape par étape  
    - Des conseils de sécurité si pertinent
    - Une note d'encouragement finale
    """

        try:
            response = self.llm.invoke(prompt)
            return response.content, steps
        except Exception as e:
            logger.error(f"Erreur LLM: {e}")
            return "Désolé, une erreur technique s'est produite. Réessayez.", []

    def chat_with_steps(
        self,
        message: str,
        session_id: str,
        user_id: str = "anonymous",
        user_profile: dict = None
    ) -> dict:
        """Point d'entrée principal"""
        user_profile = user_profile or {}
        history = self._get_history(session_id)

        print(f"🤖 Traitement: {message[:60]}...")

        answer, steps = self._chat_smart(message, history, user_profile)

        print(f"✅ Réponse générée ({len(steps)} outils utilisés)")

        # Sauvegarder dans MongoDB
        if answer:
            self._save_to_mongodb(session_id, user_id, message, answer)

        videos = self._extract_videos(answer)

        return {
            "text": answer,
            "session_id": session_id,
            "videos": videos,
            "exercises": [],
            "safety_tips": [],
            "steps": steps
        }

    def chat(
        self,
        message: str,
        session_id: str,
        user_id: str = "anonymous",
        user_profile: dict = None
    ) -> dict:
        return self.chat_with_steps(
            message=message,
            session_id=session_id,
            user_id=user_id,
            user_profile=user_profile
        )