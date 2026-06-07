import json

from openai import OpenAI

from app.core.config import settings
from app.schemas.insight import InsightOut
from app.schemas.portfolio import PortfolioOut
from app.schemas.violation import ViolationOut
from app.services.insights.base import InsightProvider

SYSTEM_PROMPT = (
    "You are a financial ops risk analyst. Use only the data provided. "
    "Never invent numbers. Be concise and factual. "
    "Return JSON with keys: summary (2-3 sentences), risk_observations (string[]), "
    "suggested_actions (string[]). Do NOT include health_score in your response."
)


class OpenAIInsightProvider(InsightProvider):
    def generate(
        self,
        portfolio: PortfolioOut,
        violations: list[ViolationOut],
        health_score: int,
    ) -> InsightOut:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        user_payload = {
            "client_id": portfolio.client_id,
            "health_score": health_score,
            "portfolio": {
                "total_market_value": portfolio.total_market_value,
                "total_realized_pnl": portfolio.total_realized_pnl,
                "total_unrealized_pnl": portfolio.total_unrealized_pnl,
                "holdings": [holding.model_dump() for holding in portfolio.holdings],
            },
            "violations": [violation.model_dump(mode="json") for violation in violations],
        }

        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(user_payload)},
            ],
        )

        content = response.choices[0].message.content
        if not content:
            raise ValueError("OpenAI returned an empty response")

        parsed = json.loads(content)
        summary = parsed.get("summary", "")
        risk_observations = parsed.get("risk_observations", [])
        suggested_actions = parsed.get("suggested_actions", [])

        if not isinstance(summary, str):
            raise ValueError("OpenAI summary must be a string")
        if not isinstance(risk_observations, list) or not all(
            isinstance(item, str) for item in risk_observations
        ):
            raise ValueError("OpenAI risk_observations must be a list of strings")
        if not isinstance(suggested_actions, list) or not all(
            isinstance(item, str) for item in suggested_actions
        ):
            raise ValueError("OpenAI suggested_actions must be a list of strings")

        return InsightOut(
            client_id=portfolio.client_id,
            provider="openai",
            health_score=health_score,
            summary=summary,
            risk_observations=risk_observations,
            suggested_actions=suggested_actions,
        )
