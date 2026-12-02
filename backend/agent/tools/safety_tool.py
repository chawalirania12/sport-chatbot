from langchain.tools import tool
import json


@tool
def safety_checker_tool(query: str) -> str:
    """
    Donne des conseils de sécurité pour éviter les blessures pendant le sport.
    Input: exercice ou situation (ex: 'deadlift avec douleur dos', 'squat débutant').
    """
    try:
        query_lower = query.lower()

        warnings = []
        tips = []

        # Règles de sécurité par exercice
        danger_rules = {
            "deadlift": {
                "injuries": ["dos", "lombaire", "hernie"],
                "warning": "Le deadlift est déconseillé en cas de douleur lombaire",
                "alternative": "Essayez le Romanian Deadlift avec poids léger"
            },
            "squat": {
                "injuries": ["genou", "ménisque"],
                "warning": "Le squat peut aggraver les douleurs de genou",
                "alternative": "Essayez le Goblet Squat avec amplitude réduite"
            },
            "push-up": {
                "injuries": ["poignet", "épaule"],
                "warning": "Les push-ups peuvent forcer sur les poignets",
                "alternative": "Utilisez des poignées de push-up pour soulager"
            },
            "burpee": {
                "injuries": ["genou", "dos", "poignet"],
                "warning": "Les burpees sont intenses pour les articulations",
                "alternative": "Faites des burpees sans saut et sans pompe"
            }
        }

        for exercise, rules in danger_rules.items():
            if exercise in query_lower:
                for injury in rules["injuries"]:
                    if injury in query_lower:
                        warnings.append(f"⚠️ {rules['warning']}")
                        tips.append(f"✅ Alternative: {rules['alternative']}")

        # Conseils généraux toujours présents
        general_tips = [
            "Toujours échauffer 5-10 minutes avant l'entraînement",
            "Boire 500ml d'eau par heure d'exercice",
            "Douleur aiguë = arrêt immédiat de l'exercice",
            "Respecter 48h de récupération par groupe musculaire",
            "Dormir 7-9h pour optimiser la récupération",
            "Progresser graduellement: +10% de charge par semaine maximum"
        ]

        return json.dumps({
            "warnings": warnings,
            "specific_tips": tips,
            "general_tips": general_tips,
            "is_safe": len(warnings) == 0
        }, ensure_ascii=False)

    except Exception as e:
        return json.dumps({"error": str(e), "general_tips": []})