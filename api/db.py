from pymongo import MongoClient, ASCENDING
from .settings import settings

_client = MongoClient(settings.MONGO_URL)
_db = _client[settings.MONGO_DB]

age_groups = _db["age_groups"]
enrollments = _db["enrollments"]

age_groups.create_index([("min_age", ASCENDING), ("max_age", ASCENDING)])
enrollments.create_index("cpf", unique=True)
