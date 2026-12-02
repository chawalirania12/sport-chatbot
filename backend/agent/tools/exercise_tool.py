from langchain.tools import tool
import json
import requests


@tool
def exercise_proposer_tool(muscle_or_category: str) -> str:
    """
    Propose des exercices similaires basés sur un muscle ou catégorie.
    Input: muscle ou catégorie (ex: pectoraux, jambes, dos, core, cardio).
    """
    try:
        from backend.rag.faiss_store import faiss_store

        # Chercher dans MongoDB local
        results = faiss_store.search_by_muscle(muscle_or_category)

        if not results:
            results = faiss_store.search_by_category(muscle_or_category)

        if not results:
            # Fallback: Wger API gratuite
            results = _fetch_wger(muscle_or_category)

        exercises_list = []
        for ex in results[:5]:
            exercises_list.append({
                "name": ex.get('name', 'N/A'),
                "difficulty": ex.get('difficulty', 'N/A'),
                "muscles": ex.get('muscles', []),
                "variations": ex.get('variations', [])[:2]
            })

        return json.dumps({
            "muscle_group": muscle_or_category,
            "count": len(exercises_list),
            "exercises": exercises_list
        }, ensure_ascii=False)

    except Exception as e:
        return json.dumps({"error": str(e), "exercises": []})


def _fetch_wger(category: str) -> list:
    """Wger API - Totalement GRATUIT sans inscription"""
    try:
        url = "https://wger.de/api/v2/exercise/"
        params = {
            "format": "json",
            "language": 2,
            "limit": 5
        }
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            return response.json().get('results', [])
    except Exception:
        pass
    return []