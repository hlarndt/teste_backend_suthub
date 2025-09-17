from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from ..models import AgeGroupCreate, AgeGroupDB
from ..auth import verify_basic_auth
from ..db import age_groups

router = APIRouter(prefix="/age-groups", tags=["age-groups"])

@router.post("", response_model=AgeGroupDB, status_code=status.HTTP_201_CREATED)
def create_age_group(payload: AgeGroupCreate, user=Depends(verify_basic_auth)):
    doc = {"min_age": payload.min_age, "max_age": payload.max_age}
    result = age_groups.insert_one(doc)
    return {"id": str(result.inserted_id), **doc}

@router.get("", response_model=list[AgeGroupDB])
def list_age_groups(user=Depends(verify_basic_auth)):
    items = []
    for doc in age_groups.find():
        items.append({"id": str(doc["_id"]), "min_age": doc["min_age"], "max_age": doc["max_age"]})
    return items

@router.delete("/{age_group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_age_group(age_group_id: str, user=Depends(verify_basic_auth)):
    try:
        oid = ObjectId(age_group_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid id")
    res = age_groups.delete_one({"_id": oid})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return
