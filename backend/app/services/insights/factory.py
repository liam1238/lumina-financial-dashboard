from app.core.config import settings
from app.schemas.insight import InsightOut
from app.schemas.portfolio import PortfolioOut
from app.schemas.violation import ViolationOut
from app.services.insights.base import InsightProvider
from app.services.insights.mock_provider import MockInsightProvider
from app.services.insights.openai_provider import OpenAIInsightProvider


def get_provider() -> InsightProvider:
    if settings.OPENAI_API_KEY:
        return OpenAIInsightProvider()
    return MockInsightProvider()


def generate_insight(
    portfolio: PortfolioOut,
    violations: list[ViolationOut],
    health_score: int,
) -> InsightOut:
    provider = get_provider()
    try:
        return provider.generate(portfolio, violations, health_score)
    except Exception:
        return MockInsightProvider().generate(portfolio, violations, health_score)
