import os
import uuid
from datetime import datetime
from typing import Optional

import boto3
from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel, Field, constr, field_validator
from mangum import Mangum

security = HTTPBasic()

def verify_basic_auth(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != os.getenv("BASIC_AUTH_USER") or credentials.password != os.getenv("BASIC_AUTH_PASS"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Basic"},
        )

dynamodb = boto3.resource("dynamodb")
age_groups_table = dynamodb.Table(os.getenv("DDB_TABLE_AGE_GROUPS", "AgeGroups"))
enrollments_table = dynamodb.Table(os.getenv("DDB_TABLE_ENROLLMENTS", "Enrollments"))
sqs = boto3.client("sqs")
SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL", "")

class AgeGroupCreate(BaseModel):
    min_age: int = Field(ge=0)
    max_age: int = Field(ge=0)
    @field_validator("max_age")
    def check_range(cls, v, values):
        min_age = values.get("min_age")
        if min_age is not None and v < min_age:
            raise ValueError("max_age must be >= min_age")
        return v

class AgeGroupDB(AgeGroupCreate):
    id: str

class EnrollmentCreate(BaseModel):
    name: constr(min_length=1)
    age: int = Field(ge=0)
    cpf: constr(min_length=11, max_length=14)

class EnrollmentDB(BaseModel):
    id: str
    name: str
    age: int
    cpf: str
    status: str
    reason: Optional[str] = None
    created_at: str
    updated_at: str

app = FastAPI(title="Backend Test API (Serverless)")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/age-groups", response_model=AgeGroupDB, status_code=201)
def create_age_group(payload: AgeGroupCreate, user=Depends(verify_basic_auth)):
    item = {"id": str(uuid.uuid4()), "min_age": int(payload.min_age), "max_age": int(payload.max_age)}
    age_groups_table.put_item(Item=item)
    return item

@app.get("/age-groups", response_model=list[AgeGroupDB])
def list_age_groups(user=Depends(verify_basic_auth)):
    resp = age_groups_table.scan()
    items = resp.get("Items", [])
    return [{"id": x["id"], "min_age": int(x["min_age"]), "max_age": int(x["max_age"])} for x in items]

@app.delete("/age-groups/{age_group_id}", status_code=204)
def delete_age_group(age_group_id: str, user=Depends(verify_basic_auth)):
    age_groups_table.delete_item(Key={"id": age_group_id})
    return

@app.post("/enrollments", status_code=202)
def request_enrollment(payload: EnrollmentCreate, user=Depends(verify_basic_auth)):
    now = datetime.utcnow().isoformat()
    enrollments_table.put_item(Item={
        "cpf": payload.cpf,
        "id": str(uuid.uuid4()),
        "name": payload.name,
        "age": int(payload.age),
        "status": "PENDING",
        "created_at": now,
        "updated_at": now,
    })
    message = {"name": payload.name, "age": int(payload.age), "cpf": payload.cpf}
    resp = sqs.send_message(QueueUrl=SQS_QUEUE_URL, MessageBody=str(message))
    return {"message": "Enrollment queued", "cpf": payload.cpf, "status": "PENDING", "messageId": resp.get("MessageId")}

@app.get("/enrollments/{cpf}", response_model=EnrollmentDB)
def get_enrollment_status(cpf: str, user=Depends(verify_basic_auth)):
    resp = enrollments_table.get_item(Key={"cpf": cpf})
    item = resp.get("Item")
    if not item:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    return {
        "id": item["id"],
        "name": item["name"],
        "age": int(item["age"]),
        "cpf": item["cpf"],
        "status": item["status"],
        "reason": item.get("reason"),
        "created_at": item["created_at"],
        "updated_at": item["updated_at"],
    }

handler = Mangum(app)
