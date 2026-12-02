from backend.rag.faiss_store import sport_vector_store
from backend.database.mongodb_client import mongo_client
from backend.config.settings import settings

# ── Données des exercices ──────────────────────────────────
EXERCISES_DATA = [
    {
        "name": "Push-up (Pompes)",
        "category": "chest",
        "muscles": ["pectoraux", "triceps", "épaules", "core"],
        "difficulty": "débutant",
        "technique": """
            Étape 1: Mains à largeur d'épaules, corps aligné tête-talons
            Étape 2: Core gainé, regard vers le sol à 45°
            Étape 3: Descendre en pliant les coudes jusqu'à frôler le sol
            Étape 4: Pousser en expirant pour revenir en position initiale
            Points clés: Coudes à 45° du corps, dos droit
        """,
        "common_errors": [
            "Dos creux ou en arrondi",
            "Coudes trop écartés à 90°",
            "Tête qui tombe vers le sol",
            "Hanches qui montent en premier"
        ],
        "variations": [
            "Push-up incliné (plus facile)",
            "Push-up décliné (plus difficile)",
            "Push-up diamant (triceps)",
            "Push-up large (pectoraux)",
            "Push-up archer (unilatéral)"
        ],
        "safety_tips": [
            "Échauffer les poignets avant (rotations)",
            "Ne jamais verrouiller les coudes",
            "Commencer sur les genoux si trop difficile",
            "Respecter 48h de récupération minimum"
        ]
    },
    {
        "name": "Squat",
        "category": "legs",
        "muscles": ["quadriceps", "fessiers", "ischio-jambiers", "core"],
        "difficulty": "débutant",
        "technique": """
            Étape 1: Pieds à largeur d'épaules, pointes légèrement tournées
            Étape 2: Bras tendus devant ou mains sur les hanches
            Étape 3: Descendre comme pour s'asseoir, dos droit
            Étape 4: Cuisses parallèles au sol minimum
            Étape 5: Pousser dans les talons pour remonter
        """,
        "common_errors": [
            "Genoux qui rentrent vers l'intérieur",
            "Talons qui se lèvent du sol",
            "Dos qui s'arrondit",
            "Amplitude insuffisante"
        ],
        "variations": [
            "Goblet squat avec kettlebell",
            "Sumo squat pour les fessiers",
            "Bulgarian split squat",
            "Pistol squat avancé",
            "Squat jump pour le cardio"
        ],
        "safety_tips": [
            "Mobiliser hanches et chevilles avant",
            "Progresser poids du corps avant d'ajouter charge",
            "Éviter si douleur genou",
            "Garder le regard droit devant"
        ]
    },
    {
        "name": "Planche (Plank)",
        "category": "core",
        "muscles": ["abdominaux", "core", "épaules", "dos"],
        "difficulty": "débutant",
        "technique": """
            Étape 1: Position sur les coudes ou les mains au sol
            Étape 2: Corps parfaitement aligné de la tête aux talons
            Étape 3: Contracter les abdominaux et les fessiers
            Étape 4: Maintenir la position sans bouger
            Durée: 20-30s débutant, 60s+ intermédiaire
        """,
        "common_errors": [
            "Hanches trop hautes ou trop basses",
            "Apnée - ne pas respirer",
            "Tête qui tombe ou remonte",
            "Épaules qui montent aux oreilles"
        ],
        "variations": [
            "Planche sur les mains",
            "Planche latérale",
            "Planche avec rotation",
            "Planche avec élévation de jambe",
            "Planche dynamique"
        ],
        "safety_tips": [
            "Arrêter si douleur lombaire",
            "Progresser en durée graduellement",
            "Maintenir une respiration régulière",
            "Ne pas compenser avec le bas du dos"
        ]
    },
    {
        "name": "Deadlift (Soulevé de terre)",
        "category": "back",
        "muscles": ["ischio-jambiers", "fessiers", "dos", "trapèzes", "core"],
        "difficulty": "intermédiaire",
        "technique": """
            Étape 1: Barre sur les pieds, largeur des hanches
            Étape 2: Genoux fléchis, dos plat, prise en pronation
            Étape 3: Barre proche des tibias, épaules au-dessus barre
            Étape 4: Pousser le sol, garder la barre contre le corps
            Étape 5: Extension complète des hanches et genoux
        """,
        "common_errors": [
            "Dos arrondi (dangereux)",
            "Barre qui s'éloigne du corps",
            "Genoux qui cèdent vers l'intérieur",
            "Hanches qui montent avant les épaules"
        ],
        "variations": [
            "Romanian Deadlift pour les ischio",
            "Sumo Deadlift pour les fessiers",
            "Trap Bar Deadlift pour débutant",
            "Single Leg Deadlift pour l'équilibre"
        ],
        "safety_tips": [
            "Apprendre la technique à vide obligatoirement",
            "Utiliser ceinture pour charges lourdes",
            "Jamais avec dos arrondi",
            "Échauffer hanches et ischio-jambiers"
        ]
    },
    {
        "name": "Pull-up (Traction)",
        "category": "back",
        "muscles": ["dorsaux", "biceps", "épaules postérieures", "core"],
        "difficulty": "intermédiaire",
        "technique": """
            Étape 1: Prise pronation, largeur d'épaules
            Étape 2: Bras tendus, épaules engagées pas aux oreilles
            Étape 3: Tirer les coudes vers le bas et l'arrière
            Étape 4: Menton au-dessus de la barre
            Étape 5: Descendre lentement de façon contrôlée
        """,
        "common_errors": [
            "Balancement du corps",
            "Épaules qui montent aux oreilles",
            "Pas d'amplitude complète",
            "Descente trop rapide non contrôlée"
        ],
        "variations": [
            "Chin-up prise supination",
            "Banded pull-up assisté",
            "Negative pull-up pour débutant",
            "Archer pull-up avancé"
        ],
        "safety_tips": [
            "Commencer par les negatives si pas assez fort",
            "Utiliser élastique de résistance",
            "Échauffer les coiffes des rotateurs",
            "Éviter si douleur épaule"
        ]
    },
    {
        "name": "Burpee",
        "category": "cardio",
        "muscles": ["corps entier", "cardio", "pectoraux", "jambes"],
        "difficulty": "intermédiaire",
        "technique": """
            Étape 1: Debout, sauter les pieds en arrière position push-up
            Étape 2: Faire une pompe complète
            Étape 3: Ramener les pieds vers les mains
            Étape 4: Sauter verticalement bras en haut
            Rythme: Contrôlé, technique avant vitesse
        """,
        "common_errors": [
            "Pompe bâclée ou absente",
            "Dos creux pendant la position planche",
            "Atterrissage trop dur sur les genoux",
            "Trop vite sans respecter la technique"
        ],
        "variations": [
            "Burpee sans saut pour débutant",
            "Burpee avec box jump",
            "Half burpee",
            "Burpee pull-up avancé"
        ],
        "safety_tips": [
            "Atterrir pieds à plat genoux fléchis",
            "Progresser le volume graduellement",
            "Pas recommandé si problèmes genoux ou dos",
            "Bien échauffer avant série intensive"
        ]
    }
]


def load_exercises_to_mongodb():
    """Charger tous les exercices dans MongoDB + FAISS"""
    collection = mongo_client.get_collection(settings.COLLECTION_EXERCISES)

    count = collection.count_documents({})
    if count > 0:
        print(f"✅ {count} exercices déjà dans MongoDB")

        # Recharger FAISS si vide
        if sport_vector_store.index.ntotal == 0:
            print("⏳ Rechargement FAISS depuis MongoDB...")
            exercises = list(collection.find({}, {"_id": 0}))
            for ex in exercises:
                text = f"""
                {ex['name']} {ex['category']}
                {' '.join(ex['muscles'])} {ex['technique']}
                """
                from backend.rag.embeddings import embedding_model
                import numpy as np
                import faiss as f

                vector = embedding_model.encode(text)
                vector_np = np.array([vector], dtype=np.float32)
                f.normalize_L2(vector_np)
                sport_vector_store.index.add(vector_np)
                sport_vector_store.id_mapping.append(ex['name'])

            sport_vector_store._save_index()
            print(f"✅ FAISS rechargé : {sport_vector_store.index.ntotal} exercices")
        return

    print(f"⏳ Chargement de {len(EXERCISES_DATA)} exercices...")

    for exercise in EXERCISES_DATA:
        sport_vector_store.add_exercise(exercise.copy())
        print(f"   ✓ {exercise['name']} ajouté")

    print(f"✅ {len(EXERCISES_DATA)} exercices chargés avec succès !")


def load_session_plans():
    """Charger des plans de séances types"""
    collection = mongo_client.get_collection(settings.COLLECTION_SESSIONS)

    if collection.count_documents({}) > 0:
        print("✅ Plans de séances déjà chargés")
        return

    plans = [
        {
            "name": "Full Body Débutant",
            "goal": "perte_poids",
            "niveau": "débutant",
            "days_per_week": 3,
            "duration_minutes": 45,
            "exercises": [
                {"name": "Push-up", "sets": 3, "reps": "8-10", "rest": "60s"},
                {"name": "Squat", "sets": 3, "reps": "12-15", "rest": "60s"},
                {"name": "Planche", "sets": 3, "reps": "30s", "rest": "45s"},
            ],
            "warmup": "5 min marche rapide + mobilité",
            "cooldown": "10 min étirements statiques"
        },
        {
            "name": "Prise de Muscle Intermédiaire",
            "goal": "prise_muscle",
            "niveau": "intermédiaire",
            "days_per_week": 4,
            "duration_minutes": 60,
            "exercises": [
                {"name": "Deadlift", "sets": 4, "reps": "5-6", "rest": "2min"},
                {"name": "Pull-up", "sets": 4, "reps": "6-8", "rest": "90s"},
                {"name": "Push-up décliné", "sets": 4, "reps": "10-12", "rest": "90s"},
            ],
            "warmup": "10 min vélo + activation musculaire",
            "cooldown": "10 min étirements ciblés"
        }
    ]

    collection.insert_many(plans)
    print(f"✅ {len(plans)} plans de séances chargés")