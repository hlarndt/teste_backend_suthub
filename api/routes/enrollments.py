from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from ..models import EnrollmentCreate, EnrollmentDB
from ..auth import verify_basic_auth
from ..db import enrollments
from ..tasks import enqueue_enrollment

router = APIRouter(prefix="/enrollments", tags=["enrollments"])

@router.post("", status_code=status.HTTP_202_ACCEPTED)
def request_enrollment(payload: EnrollmentCreate, user=Depends(verify_basic_auth)):
    now = datetime.utcnow()
    doc = {
        "name": payload.name,
        "age": payload.age,
        "cpf": payload.cpf,
        "status": "PENDING",
        "created_at": now,
        "updated_at": now,
    }
    enrollments.update_one({"cpf": payload.cpf}, {"$set": doc}, upsert=True)
    enqueue_enrollment.delay(payload.model_dump())
    return {"message": "Enrollment queued", "cpf": payload.cpf, "status": "PENDING"}

@router.get("/{cpf}", response_model=EnrollmentDB)
def get_enrollment_status(cpf: str, user=Depends(verify_basic_auth)):
    doc = enrollments.find_one({"cpf": cpf})
    if not doc:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    return {
        "id": str(doc["_id"]),
        "name": doc["name"],
        "age": doc["age"],
        "cpf": doc["cpf"],
        "status": doc["status"],
        "reason": doc.get("reason"),
        "created_at": doc["created_at"],
        "updated_at": doc["updated_at"],
    }
