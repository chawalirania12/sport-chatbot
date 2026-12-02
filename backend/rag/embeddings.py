from sentence_transformers import SentenceTransformer
from backend.config.settings import settings


class EmbeddingModel:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(self):
        if self._model is None:
            print("⏳ Chargement embeddings...")
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            print("✅ Embeddings prêts")
        return self._model

    def encode(self, text: str) -> list:
        model = self.load()
        embedding = model.encode(text, normalize_embeddings=True)
        return embedding.tolist()


embedding_model = EmbeddingModel()