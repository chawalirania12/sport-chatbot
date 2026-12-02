import streamlit as st
import requests
import uuid

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="💪 Sport Coach IA",
    page_icon="🏋️",
    layout="wide"
)

# ── CSS Design ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Thinking steps */
    .thinking-box {
        background: linear-gradient(135deg, #1e3a5f 0%, #0d2137 100%);
        border-left: 4px solid #00d4ff;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
        color: white;
        font-family: monospace;
        font-size: 0.85rem;
    }
    .step-tool {
        background: #0d3b2e;
        border-left: 4px solid #00ff88;
        border-radius: 8px;
        padding: 10px 14px;
        margin: 6px 0;
        color: #00ff88;
        font-family: monospace;
        font-size: 0.82rem;
    }
    .step-observation {
        background: #2d1f0e;
        border-left: 4px solid #ff9500;
        border-radius: 8px;
        padding: 10px 14px;
        margin: 6px 0;
        color: #ffb347;
        font-family: monospace;
        font-size: 0.80rem;
    }
    .final-answer {
        background: linear-gradient(135deg, #0d3b2e, #0a2a1f);
        border: 1px solid #00ff88;
        border-radius: 10px;
        padding: 14px;
        margin: 10px 0;
    }
    /* Badges outils */
    .tool-badge {
        display: inline-block;
        background: #00d4ff22;
        border: 1px solid #00d4ff;
        border-radius: 12px;
        padding: 2px 10px;
        color: #00d4ff;
        font-size: 0.75rem;
        margin: 2px;
    }
</style>
""", unsafe_allow_html=True)

# ── Noms des outils en français ─────────────────────────────
TOOL_NAMES = {
    "rag_sport_tool": "🔍 Recherche Base de Connaissances",
    "youtube_search_tool": "📹 Recherche YouTube",
    "exercise_proposer_tool": "💪 Proposer Exercices",
    "session_builder_tool": "📅 Créer Séance",
    "safety_checker_tool": "🛡️ Vérification Sécurité"
}

TOOL_ICONS = {
    "rag_sport_tool": "🔍",
    "youtube_search_tool": "📹",
    "exercise_proposer_tool": "💪",
    "session_builder_tool": "📅",
    "safety_checker_tool": "🛡️"
}

# ── Session State ──────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_message" not in st.session_state:
    st.session_state.pending_message = None

# ── Sidebar ────────────────────────────────────────────────
with st.sidebar:
    st.title("🏋️ Sport Coach IA")
    st.caption("Groq • LangChain • MongoDB")
    st.divider()

    st.header("👤 Mon Profil")
    niveau = st.selectbox(
        "Niveau sportif",
        ["débutant", "intermédiaire", "avancé"]
    )
    objectifs = st.multiselect(
        "Mes objectifs",
        ["perte_poids", "prise_muscle", "endurance",
         "flexibilité", "force", "maintien"],
        default=["perte_poids"]
    )
    blessures = st.text_area(
        "Blessures / Contraintes",
        placeholder="Ex: douleur genou droit...",
        height=80
    )

    st.divider()
    st.subheader("⚡ Questions rapides")

    quick_questions = [
        ("💪", "Comment faire des pompes correctement ?"),
        ("🦵", "Exercices pour renforcer les jambes"),
        ("🏃", "Crée-moi un programme cardio débutant"),
        ("📅", "Séance musculation 3 jours semaine"),
        ("🧘", "Étirements après entraînement"),
        ("⚠️", "Comment éviter les blessures au dos ?"),
    ]

    for emoji, question in quick_questions:
        if st.button(
            f"{emoji} {question[:30]}...",
            use_container_width=True,
            key=f"quick_{question[:20]}"
        ):
            st.session_state.pending_message = question

    st.divider()

    # Statut serveur
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        if r.status_code == 200:
            st.success("✅ Serveur connecté")
        else:
            st.error("❌ Erreur serveur")
    except Exception:
        st.error("❌ Serveur non disponible")

    if st.button("🗑️ Nouvelle conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.pending_message = None
        st.rerun()

# ── Header principal ───────────────────────────────────────
st.title("🏋️ Sport Coach IA")
st.caption("Assistant sportif intelligent avec raisonnement transparent")

# ── Message de bienvenue ───────────────────────────────────
if not st.session_state.messages:
    with st.chat_message("assistant"):
        st.markdown("""
👋 **Bonjour ! Je suis votre Coach IA.**

Je raisonne **étape par étape** avant de vous répondre :
- 🔍 Je cherche dans ma base de connaissances
- 📹 Je trouve des vidéos explicatives
- 💪 Je propose des exercices adaptés
- 🛡️ Je vérifie la sécurité pour vous

**Posez-moi votre question sportive !** 💬
        """)


def display_thinking_steps(steps: list):
    """Afficher les étapes de raisonnement de l'agent"""
    if not steps:
        return

    with st.expander("🧠 Voir le raisonnement de l'agent", expanded=True):

        for i, step in enumerate(steps, 1):
            tool_name = step.get("tool", "unknown")
            tool_label = TOOL_NAMES.get(tool_name, tool_name)
            tool_icon = TOOL_ICONS.get(tool_name, "🔧")

            # Étape : Outil utilisé
            st.markdown(
                f"""<div class="step-tool">
                <strong>Étape {i} → {tool_label}</strong><br/>
                📥 <em>Input:</em> {step.get('input', '')[:200]}
                </div>""",
                unsafe_allow_html=True
            )

            # Résultat de l'outil
            output = step.get("output", "")
            if output:
                # Nettoyer le JSON pour affichage
                try:
                    import json
                    parsed = json.loads(output)
                    display_output = json.dumps(
                        parsed, ensure_ascii=False, indent=2
                    )[:400]
                except Exception:
                    display_output = output[:400]

                st.markdown(
                    f"""<div class="step-observation">
                    📤 <strong>Résultat:</strong><br/>
                    <pre style="color:#ffb347;margin:4px 0;white-space:pre-wrap;">
{display_output}{"..." if len(output) > 400 else ""}
                    </pre>
                    </div>""",
                    unsafe_allow_html=True
                )


def display_message(msg: dict):
    """Afficher un message avec ses métadonnées"""
    with st.chat_message(msg["role"]):

        # Afficher étapes si c'est l'assistant
        if msg["role"] == "assistant" and msg.get("steps"):
            display_thinking_steps(msg["steps"])

        # Afficher le texte de la réponse
        st.markdown(msg["content"])

        # Afficher vidéos
        if msg.get("videos") and len(msg["videos"]) > 0:
            st.markdown("#### 📹 Vidéos explicatives")
            cols = st.columns(min(3, len(msg["videos"])))
            for i, video in enumerate(msg["videos"][:3]):
                with cols[i]:
                    if video.get("thumbnail"):
                        st.image(video["thumbnail"], use_column_width=True)
                    if video.get("url"):
                        title = video.get("title", "Voir")[:40]
                        st.markdown(f"[▶ {title}]({video['url']})")

        # Afficher exercices
        if msg.get("exercises") and len(msg["exercises"]) > 0:
            st.markdown("#### 🔄 Exercices similaires")
            cols = st.columns(min(3, len(msg["exercises"])))
            for i, ex in enumerate(msg["exercises"][:3]):
                with cols[i]:
                    with st.container(border=True):
                        st.markdown(f"**{ex.get('name', '')}**")
                        st.caption(f"Niveau: {ex.get('difficulty', 'N/A')}")


# ── Afficher historique ────────────────────────────────────
for msg in st.session_state.messages:
    display_message(msg)


def send_message(user_input: str):
    """Envoyer message et afficher réponse avec raisonnement"""

    if not user_input or not user_input.strip():
        return

    # Afficher message utilisateur
    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # Réponse de l'assistant
    with st.chat_message("assistant"):

        # Zone de raisonnement en temps réel
        thinking_placeholder = st.empty()
        steps_display = []

        with st.spinner("🧠 Coach IA analyse votre question..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "session_id": st.session_state.session_id,
                        "message": user_input,
                        "user_profile": {
                            "niveau": niveau,
                            "objectifs": objectifs,
                            "blessures": blessures
                        }
                    },
                    timeout=180
                )

                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("text", "")
                    steps = data.get("steps", [])
                    videos = data.get("videos", [])
                    exercises = data.get("exercises", [])

                    # Afficher les étapes de raisonnement
                    thinking_placeholder.empty()

                    if steps:
                        display_thinking_steps(steps)

                    # Afficher la réponse finale
                    st.markdown(answer)

                    # Afficher vidéos
                    if videos:
                        st.markdown("#### 📹 Vidéos explicatives")
                        cols = st.columns(min(3, len(videos)))
                        for i, video in enumerate(videos[:3]):
                            with cols[i]:
                                if video.get("thumbnail"):
                                    st.image(
                                        video["thumbnail"],
                                        use_column_width=True
                                    )
                                if video.get("url"):
                                    title = video.get("title", "Voir")[:40]
                                    st.markdown(
                                        f"[▶ {title}]({video['url']})"
                                    )

                    # Afficher exercices
                    if exercises:
                        st.markdown("#### 🔄 Exercices similaires")
                        cols = st.columns(min(3, len(exercises)))
                        for i, ex in enumerate(exercises[:3]):
                            with cols[i]:
                                with st.container(border=True):
                                    st.markdown(
                                        f"**{ex.get('name', '')}**"
                                    )
                                    st.caption(
                                        f"Niveau: {ex.get('difficulty', '')}"
                                    )

                    # Sauvegarder dans historique
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "videos": videos,
                        "exercises": exercises,
                        "steps": steps  # ← Sauvegarder les étapes
                    })

                else:
                    error = f"❌ Erreur {response.status_code}: {response.text}"
                    st.error(error)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error,
                        "steps": []
                    })

            except requests.exceptions.Timeout:
                msg = "⏱️ Timeout - Le modèle prend trop de temps. Réessayez."
                st.warning(msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": msg,
                    "steps": []
                })

            except requests.exceptions.ConnectionError:
                msg = "❌ Serveur non disponible. Vérifiez le backend."
                st.error(msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": msg,
                    "steps": []
                })

            except Exception as e:
                msg = f"❌ Erreur: {str(e)}"
                st.error(msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": msg,
                    "steps": []
                })


# ── Input utilisateur ──────────────────────────────────────
user_input = st.chat_input("Posez votre question sportive... 💬")

if user_input:
    send_message(user_input)
    st.rerun()

elif st.session_state.pending_message:
    msg = st.session_state.pending_message
    st.session_state.pending_message = None
    send_message(msg)
    st.rerun()