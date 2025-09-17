from pydantic import BaseModel, Field, constr, field_validator
from typing import Optional
from datetime import datetime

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
    created_at: datetime
    updated_at: datetime
