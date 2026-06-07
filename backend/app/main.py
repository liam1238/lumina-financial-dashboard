from fastapi import FastAPI

from app.db.base import Base
from app.db.session import engine
from app.models import Transaction  # noqa: F401 — register ORM model with metadata
from app.routers import clients, health, transactions

app = FastAPI(title="Lumina Ops Dashboard", version="0.1.0")

app.include_router(health.router)
app.include_router(transactions.router)
app.include_router(clients.router)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
