from langchain.tools import tool
import json


def _generate_plan(niveau: str, objectif: str, jours: int) -> dict:
    """Génère un plan de séance - accessible depuis sport_agent"""

    exercises_map = {
        "perte_poids": [
            {"name": "Burpees", "sets": 4, "reps": "10", "rest": "45s"},
            {"name": "Squat Jump", "sets": 3, "reps": "15", "rest": "30s"},
            {"name": "Mountain Climbers", "sets": 3, "reps": "30s", "rest": "30s"},
            {"name": "Push-up", "sets": 3, "reps": "12", "rest": "45s"},
            {"name": "Planche", "sets": 3, "reps": "30s", "rest": "30s"},
        ],
        "prise_muscle": [
            {"name": "Squat", "sets": 4, "reps": "8-10", "rest": "90s"},
            {"name": "Push-up décliné", "sets": 4, "reps": "10-12", "rest": "90s"},
            {"name": "Deadlift", "sets": 3, "reps": "6-8", "rest": "2min"},
            {"name": "Pull-up", "sets": 3, "reps": "6-8", "rest": "90s"},
        ],
        "cardio": [
            {"name": "Course 20min", "sets": 1, "reps": "20min", "rest": "0s"},
            {"name": "Corde à sauter", "sets": 5, "reps": "2min", "rest": "1min"},
            {"name": "Vélo stationnaire", "sets": 1, "reps": "30min", "rest": "0s"},
        ],
        "general": [
            {"name": "Push-up", "sets": 3, "reps": "10", "rest": "60s"},
            {"name": "Squat", "sets": 3, "reps": "12", "rest": "60s"},
            {"name": "Planche", "sets": 3, "reps": "30s", "rest": "45s"},
            {"name": "Fentes", "sets": 3, "reps": "10/jambe", "rest": "60s"},
        ]
    }

    exercises = exercises_map.get(objectif, exercises_map["general"])

    # Adapter au niveau débutant
    if niveau == "débutant":
        for ex in exercises:
            ex = ex.copy()
            ex["sets"] = max(2, ex["sets"] - 1)

    return {
        "nom_plan": f"Programme {objectif.replace('_', ' ')} - {niveau}",
        "niveau": niveau,
        "objectif": objectif,
        "jours_par_semaine": jours,
        "duree_seance": "45-60 minutes",
        "echauffement": "5-10 min cardio léger + mobilité articulaire",
        "exercices": exercises,
        "retour_au_calme": "10 min étirements statiques",
        "conseil": "Augmenter progressivement chaque semaine"
    }


@tool
def session_builder_tool(params: str) -> str:
    """
    Crée un programme de séances sportives personnalisé.
    Input: description en texte libre du programme voulu.
    Exemple: débutant perte de poids 3 jours par semaine
    """
    try:
        params_lower = params.lower()

        # Détecter niveau
        if "débutant" in params_lower or "debutant" in params_lower:
            niveau = "débutant"
        elif "avancé" in params_lower or "avance" in params_lower:
            niveau = "avancé"
        else:
            niveau = "intermédiaire"

        # Détecter objectif
        if any(w in params_lower for w in ["perte", "mincir", "maigrir", "poids"]):
            objectif = "perte_poids"
        elif any(w in params_lower for w in ["muscle", "masse", "musculation"]):
            objectif = "prise_muscle"
        elif any(w in params_lower for w in ["cardio", "endurance", "course"]):
            objectif = "cardio"
        else:
            objectif = "general"

        # Détecter jours
        jours = 3
        for n in ["2", "3", "4", "5", "6"]:
            if n + " jour" in params_lower:
                jours = int(n)
                break

        plan = _generate_plan(niveau, objectif, jours)
        return json.dumps(plan, ensure_ascii=False)

    except Exception as e:
        return json.dumps({"error": str(e)})