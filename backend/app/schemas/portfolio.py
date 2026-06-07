from pydantic import BaseModel


class ViolationCountsOut(BaseModel):
    error: int = 0
    warning: int = 0


class HoldingOut(BaseModel):
    isin: str
    quantity: float
    average_cost: float
    market_price: float
    market_value: float
    realized_pnl: float
    unrealized_pnl: float


class PortfolioOut(BaseModel):
    client_id: str
    total_market_value: float
    total_realized_pnl: float
    total_unrealized_pnl: float
    holdings: list[HoldingOut]


class ClientSummaryOut(BaseModel):
    client_id: str
    portfolio_value: float
    holdings_count: int
    violation_counts: ViolationCountsOut
