# 🏋️ Sport Coach IA

Chatbot sportif intelligent propulsé par **Groq + LangChain + MongoDB**

## 🚀 Installation

### 1. Cloner le projet
git clone https://github.com/ton-username/sport-chatbot.git
cd sport-chatbot

### 2. Créer environnement virtuel
python -m venv venv
venv\Scripts\activate  # Windows

### 3. Installer les dépendances
pip install -r requirements.txt

### 4. Configurer les variables d'environnement
copy .env.example .env
# Remplir .env avec vos clés API

### 5. Lancer MongoDB
net start MongoDB

### 6. Lancer le backend
uvicorn backend.api.main:app --reload --port 8000

### 7. Lancer le frontend
streamlit run frontend/app.py

## 🔑 APIs nécessaires (toutes gratuites)
- Groq API : https://console.groq.com
- YouTube API : https://console.developers.google.com

## 🛠️ Stack technique
- LLM : Groq (LLaMA 3.1)
- Agent : LangChain
- Base de données : MongoDB
- Recherche vectorielle : FAISS
- Frontend : Streamlit
- Backend : FastAPI