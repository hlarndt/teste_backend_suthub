import time
from datetime import datetime
from pymongo import MongoClient
from api.settings import settings
from .celery_app import celery_app

def _age_fits_group(age_groups, age: int) -> bool:
    for g in age_groups.find({}):
        if g["min_age"] <= age <= g["max_age"]:
            return True
    return False

@celery_app.task(name="enqueue_enrollment")
def process_enrollment(payload: dict):
    start = time.time()

    client = MongoClient(settings.MONGO_URL)
    db = client[settings.MONGO_DB]
    age_groups = db["age_groups"]
    enrollments = db["enrollments"]

    name = payload["name"]
    age = int(payload["age"])
    cpf = payload["cpf"]

    if _age_fits_group(age_groups, age):
        status = "APPROVED"
        reason = None
    else:
        status = "REJECTED"
        reason = "No matching age group"

    now = datetime.utcnow()
    enrollments.update_one(
        {"cpf": cpf},
        {"$set": {"status": status, "reason": reason, "updated_at": now}},
        upsert=True,
    )

    elapsed = time.time() - start
    rem = 2.0 - elapsed
    if rem > 0:
        time.sleep(rem)
