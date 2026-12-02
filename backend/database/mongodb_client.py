from pymongo import MongoClient
from backend.config.settings import settings


class MongoDBClient:
    _instance = None
    _client = None
    _db = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        try:
            self._client = MongoClient(settings.MONGODB_URI)
            self._client.admin.command('ping')
            self._db = self._client[settings.MONGODB_DB_NAME]
            print("✅ MongoDB connecté !")
            return self._db
        except Exception as e:
            print(f"❌ Erreur MongoDB : {e}")
            raise

    @property
    def db(self):
        if self._db is None:
            self.connect()
        return self._db

    def get_collection(self, name: str):
        return self.db[name]

    def close(self):
        if self._client:
            self._client.close()


mongo_client = MongoDBClient()