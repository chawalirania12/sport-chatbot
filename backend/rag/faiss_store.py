import faiss
import numpy as np
import pickle
import os
import logging

logger = logging.getLogger(__name__)


class FaissVectorStore:

    FAISS_PATH = "faiss_index/index.faiss"
    MAPPING_PATH = "faiss_index/mapping.pkl"

    def __init__(self):
        self._collection = None
        self.dimension = 384
        self.index = None
        self.id_mapping = []
        self._load_or_create_index()

    @property
    def collection(self):
        """Connexion lazy à MongoDB"""
        if self._collection is None:
            from backend.database.mongodb_client import mongo_client
            from backend.config.settings import settings
            self._collection = mongo_client.get_collection(
                settings.COLLECTION_EXERCISES
            )
        return self._collection

    def _load_or_create_index(self):
        """Charger FAISS existant ou créer nouveau"""
        os.makedirs("faiss_index", exist_ok=True)

        if os.path.exists(self.FAISS_PATH) and os.path.exists(self.MAPPING_PATH):
            try:
                self.index = faiss.read_index(self.FAISS_PATH)
                with open(self.MAPPING_PATH, "rb") as f:
                    self.id_mapping = pickle.load(f)
                print(f"✅ FAISS chargé : {self.index.ntotal} exercices")
            except Exception as e:
                print(f"⚠️ Erreur FAISS : {e} → Nouveau index")
                self._create_new_index()
        else:
            self._create_new_index()

    def _create_new_index(self):
        self.index = faiss.IndexFlatIP(self.dimension)
        self.id_mapping = []
        print("✅ Nouvel index FAISS créé")

    def _save_index(self):
        try:
            faiss.write_index(self.index, self.FAISS_PATH)
            with open(self.MAPPING_PATH, "wb") as f:
                pickle.dump(self.id_mapping, f)
        except Exception as e:
            logger.error(f"Erreur sauvegarde FAISS : {e}")

    def add_exercise(self, exercise_data: dict) -> bool:
        try:
            from backend.rag.embeddings import embedding_model

            text = f"""
            {exercise_data['name']}
            {exercise_data['category']}
            {' '.join(exercise_data['muscles'])}
            {exercise_data['technique']}
            """

            vector = embedding_model.encode(text)
            vector_np = np.array([vector], dtype=np.float32)
            faiss.normalize_L2(vector_np)

            # Sauvegarder dans MongoDB
            existing = self.collection.find_one({"name": exercise_data['name']})
            if not existing:
                self.collection.insert_one(exercise_data.copy())

            # Ajouter dans FAISS
            self.index.add(vector_np)
            self.id_mapping.append(exercise_data['name'])
            self._save_index()

            return True

        except Exception as e:
            logger.error(f"Erreur ajout exercice : {e}")
            return False

    def search(self, query: str, top_k: int = 5) -> list:
        try:
            if self.index.ntotal == 0:
                return []

            from backend.rag.embeddings import embedding_model

            query_vector = embedding_model.encode(query)
            query_np = np.array([query_vector], dtype=np.float32)
            faiss.normalize_L2(query_np)

            scores, indices = self.index.search(query_np, top_k)

            results = []
            for i, idx in enumerate(indices[0]):
                if idx == -1:
                    continue

                exercise_name = self.id_mapping[idx]
                score = float(scores[0][i])

                if score > 0.2:
                    exercise = self.collection.find_one(
                        {"name": exercise_name},
                        {"_id": 0}
                    )
                    if exercise:
                        exercise["score"] = round(score, 3)
                        results.append(exercise)

            return results

        except Exception as e:
            logger.error(f"Erreur recherche FAISS : {e}")
            return []

    def search_by_muscle(self, muscle: str, limit: int = 5) -> list:
        try:
            return list(
                self.collection.find(
                    {"muscles": {"$regex": muscle, "$options": "i"}},
                    {"_id": 0}
                ).limit(limit)
            )
        except Exception as e:
            logger.error(f"Erreur recherche muscle : {e}")
            return []

    def search_by_category(
        self,
        category: str,
        difficulty: str = None,
        limit: int = 5
    ) -> list:
        try:
            query = {"category": {"$regex": category, "$options": "i"}}
            if difficulty:
                query["difficulty"] = difficulty

            return list(
                self.collection.find(query, {"_id": 0}).limit(limit)
            )
        except Exception as e:
            logger.error(f"Erreur recherche catégorie : {e}")
            return []


# ── Instances globales (les DEUX noms pour compatibilité) ──
faiss_store = FaissVectorStore()
sport_vector_store = faiss_store        # ← Alias pour data_loader.py