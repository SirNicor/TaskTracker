from fastapi import APIRouter

from app.decorators import log_execution_time

router = APIRouter(tags=["health"])


@router.get("/health")
@log_execution_time
def health_check() -> dict[str, str]:
    return {"status": "ok"}