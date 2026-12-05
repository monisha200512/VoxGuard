
from fastapi import FastAPI

from src.voxguard.api.routes import router

app = FastAPI(
    title="VoxGuard",
    description="AI Voice Agent Safety and Invariant Verification Platform",
    version="1.0.0",
)

app.include_router(
    router,
    prefix="/api/v1",
    tags=["Conversation Audit"],
)


@app.get("/")
def root():
    return {
        "message": "Welcome to VoxGuard",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
