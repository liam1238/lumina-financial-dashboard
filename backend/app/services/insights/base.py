from abc import ABC, abstractmethod

from app.schemas.insight import InsightOut
from app.schemas.portfolio import PortfolioOut
from app.schemas.violation import ViolationOut


class InsightProvider(ABC):
    @abstractmethod
    def generate(
        self,
        portfolio: PortfolioOut,
        violations: list[ViolationOut],
        health_score: int,
    ) -> InsightOut:
        raise NotImplementedError
