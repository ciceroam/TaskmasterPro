from typing import Dict

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import settings
from app.infrastructure.database.connection import engine
from app.infrastructure.database.models import Base
from app.presentation.routers.task_router import router as task_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "type": type(exc).__name__},
    )


app.include_router(task_router)


@app.get("/health", tags=["Health"])
def health_check() -> Dict[str, str]:
    return {"status": "ok"}
