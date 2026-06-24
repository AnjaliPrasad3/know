from fastapi import FastAPI

from app.database import Base
from app.database import engine

from app.models import Project
from app.models import Category
from app.models import BOQItem
from app.api.upload import router as upload_router

# Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="BOQ AI Assistant"
)

@app.get("/")
def health():

    return {
        "status": "running"
    }

app.include_router(upload_router)