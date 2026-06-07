from typing import Literal

from pydantic import BaseModel


class InsightOut(BaseModel):
    client_id: str
    provider: Literal["openai", "mock"]
    health_score: int
    summary: str
    risk_observations: list[str]
    suggested_actions: list[str]
