from fastapi import FastAPI

from backend.routes import router
from database.database import create_tables

create_tables()

app = FastAPI(
    title="AI Quality Monitor API",
    description="Backend API for monitoring and evaluating AI applications",
    version="1.0.0",
)


@app.get("/")
def root():
    return {"message": "AI Quality Monitor API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


app.include_router(router, prefix="/api")