from app.enums import ViolationType
from app.schemas.portfolio import PortfolioOut
from app.schemas.violation import ViolationOut


def compute_health_score(
    violations: list[ViolationOut],
    portfolio: PortfolioOut,
) -> int:
    score = 100

    for violation in violations:
        if violation.type == ViolationType.SHORT_SELLING:
            score -= 25
        elif violation.type == ViolationType.CONCENTRATION_RISK:
            score -= 15
        elif violation.type == ViolationType.DAY_TRADING:
            score -= 10

    if portfolio.total_realized_pnl < 0:
        if portfolio.total_market_value > 0:
            loss_ratio = abs(portfolio.total_realized_pnl) / portfolio.total_market_value
            score -= min(10, int(loss_ratio * 100))
        else:
            score -= 10

    return max(0, min(100, score))
