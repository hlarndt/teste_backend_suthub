from fastapi import FastAPI
from .routes.age_groups import router as age_groups_router
from .routes.enrollments import router as enrollments_router

app = FastAPI(
    title="Backend Test API",
    version="1.0.0",
    description="Age Groups and Enrollment API with queue-based processing."
)

app.include_router(age_groups_router)
app.include_router(enrollments_router)

@app.get("/health")
def health():
    return {"status": "ok"}
