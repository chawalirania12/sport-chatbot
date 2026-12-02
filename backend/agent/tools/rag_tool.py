from langchain.tools import tool


@tool
def rag_sport_tool(query: str) -> str:
    """
    Cherche dans la base de connaissances sportives MongoDB.
    Utilise pour obtenir la technique d'un exercice, muscles ciblés, erreurs communes.
    Input: nom ou description d'un exercice sportif.
    """
    try:
        from backend.rag.faiss_store import faiss_store

        results = faiss_store.search(query, top_k=3)

        if not results:
            # Fallback recherche par texte MongoDB
            results = faiss_store.search_by_muscle(query)

        if not results:
            return "Aucun exercice trouvé. Je vais répondre avec mes connaissances générales."

        formatted = []
        for ex in results:
            text = f"""
Exercice: {ex.get('name', 'N/A')}
Muscles ciblés: {', '.join(ex.get('muscles', []))}
Niveau: {ex.get('difficulty', 'N/A')}
Technique: {ex.get('technique', 'N/A')}
Erreurs communes: {', '.join(ex.get('common_errors', []))}
Variations: {', '.join(ex.get('variations', []))}
Conseils sécurité: {', '.join(ex.get('safety_tips', []))}
"""
            formatted.append(text)

        return "\n---\n".join(formatted)

    except Exception as e:
        return f"Erreur lors de la recherche: {str(e)}"