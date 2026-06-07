from app.enums import ViolationType
from app.schemas.insight import InsightOut
from app.schemas.portfolio import PortfolioOut
from app.schemas.violation import ViolationOut
from app.services.insights.base import InsightProvider


class MockInsightProvider(InsightProvider):
    def generate(
        self,
        portfolio: PortfolioOut,
        violations: list[ViolationOut],
        health_score: int,
    ) -> InsightOut:
        risk_observations: list[str] = []
        suggested_actions: list[str] = []

        error_count = sum(1 for v in violations if v.type == ViolationType.SHORT_SELLING)
        concentration_count = sum(
            1 for v in violations if v.type == ViolationType.CONCENTRATION_RISK
        )
        day_trading_count = sum(1 for v in violations if v.type == ViolationType.DAY_TRADING)

        if not violations:
            risk_observations.append("No compliance violations detected.")
        else:
            for violation in violations:
                risk_observations.append(violation.message)

        if portfolio.total_market_value > 0:
            for holding in portfolio.holdings:
                share = holding.market_value / portfolio.total_market_value
                if share > 0.50:
                    pct = round(share * 100)
                    observation = f"{holding.isin} represents {pct}% of portfolio market value."
                    if observation not in risk_observations:
                        risk_observations.append(observation)

        if portfolio.total_realized_pnl < 0:
            risk_observations.append(
                f"Total realized P&L is negative ({portfolio.total_realized_pnl:g})."
            )
        elif portfolio.total_realized_pnl > 0:
            risk_observations.append(
                f"Total realized P&L is positive ({portfolio.total_realized_pnl:g})."
            )

        if portfolio.total_unrealized_pnl < 0:
            risk_observations.append(
                f"Total unrealized P&L is negative ({portfolio.total_unrealized_pnl:g})."
            )

        if error_count:
            suggested_actions.append("Review flagged sell transactions for settlement risk.")
        if concentration_count:
            suggested_actions.append("Diversify holdings to reduce single-ISIN concentration.")
        if day_trading_count:
            suggested_actions.append(
                "Review high-frequency buy/sell activity for day-trading policy compliance."
            )
        if portfolio.total_realized_pnl < 0:
            suggested_actions.append("Investigate positions contributing to realized losses.")
        if not suggested_actions:
            suggested_actions.append("Maintain current compliance posture and monitor holdings.")

        if not violations:
            summary = (
                f"Client {portfolio.client_id} has a clean compliance profile with a health "
                f"score of {health_score}. Portfolio value is {portfolio.total_market_value:g} "
                f"across {len(portfolio.holdings)} holding(s)."
            )
        else:
            parts: list[str] = []
            if error_count:
                parts.append(
                    f"{error_count} short-selling error{'s' if error_count != 1 else ''}"
                )
            if concentration_count:
                parts.append(
                    f"{concentration_count} concentration warning"
                    f"{'s' if concentration_count != 1 else ''}"
                )
            if day_trading_count:
                parts.append(
                    f"{day_trading_count} day-trading warning"
                    f"{'s' if day_trading_count != 1 else ''}"
                )
            summary = (
                f"Client {portfolio.client_id} has a health score of {health_score} with "
                f"{', '.join(parts)}. Portfolio value is {portfolio.total_market_value:g}."
            )

        return InsightOut(
            client_id=portfolio.client_id,
            provider="mock",
            health_score=health_score,
            summary=summary,
            risk_observations=risk_observations,
            suggested_actions=suggested_actions,
        )
