from fastapi import APIRouter

from app.db.session import check_db_connection

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    db_status = "connected" if check_db_connection() else "disconnected"
    return {"status": "ok", "db": db_status}
