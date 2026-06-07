from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.enums.action import ActionType
from app.models.transaction import Transaction
from app.schemas.portfolio import (
    ClientSummaryOut,
    HoldingOut,
    PortfolioOut,
    ViolationCountsOut,
)


class PortfolioService:
    @staticmethod
    def get_portfolio(client_id: str, db: Session) -> PortfolioOut | None:
        transactions = list(
            db.scalars(
                select(Transaction)
                .where(Transaction.client_id == client_id)
                .order_by(Transaction.timestamp)
            ).all()
        )
        if not transactions:
            return None

        holding_states = PortfolioService._compute_holding_states(transactions)
        isins = list(holding_states.keys())
        market_prices = PortfolioService._get_market_prices(isins, db)

        holdings: list[HoldingOut] = []
        total_market_value = 0.0
        total_realized_pnl = 0.0
        total_unrealized_pnl = 0.0

        for isin in sorted(holding_states):
            state = holding_states[isin]
            quantity = state["quantity"]
            if quantity <= 0:
                continue

            average_cost = state["average_cost"]
            realized_pnl = state["realized_pnl"]
            market_price = market_prices[isin]
            market_value = market_price * quantity
            unrealized_pnl = (market_price - average_cost) * quantity

            holdings.append(
                HoldingOut(
                    isin=isin,
                    quantity=quantity,
                    average_cost=round(average_cost, 4),
                    market_price=round(market_price, 4),
                    market_value=round(market_value, 4),
                    realized_pnl=round(realized_pnl, 4),
                    unrealized_pnl=round(unrealized_pnl, 4),
                )
            )
            total_market_value += market_value
            total_realized_pnl += realized_pnl
            total_unrealized_pnl += unrealized_pnl

        return PortfolioOut(
            client_id=client_id,
            total_market_value=round(total_market_value, 4),
            total_realized_pnl=round(total_realized_pnl, 4),
            total_unrealized_pnl=round(total_unrealized_pnl, 4),
            holdings=holdings,
        )

    @staticmethod
    def get_all_clients(db: Session) -> list[ClientSummaryOut]:
        client_ids = db.scalars(select(Transaction.client_id).distinct().order_by(Transaction.client_id)).all()

        summaries: list[ClientSummaryOut] = []
        for client_id in client_ids:
            portfolio = PortfolioService.get_portfolio(client_id, db)
            if portfolio is None:
                continue

            from app.services.violation_service import ViolationService

            violation_counts = ViolationService.count_by_severity(
                ViolationService.get_violations(client_id, db)
            )
            summaries.append(
                ClientSummaryOut(
                    client_id=client_id,
                    portfolio_value=portfolio.total_market_value,
                    holdings_count=len(portfolio.holdings),
                    violation_counts=ViolationCountsOut(**violation_counts),
                )
            )

        return summaries

    @staticmethod
    def _compute_holding_states(
        transactions: list[Transaction],
    ) -> dict[str, dict[str, float]]:
        grouped: dict[str, list[Transaction]] = defaultdict(list)
        for transaction in transactions:
            grouped[transaction.isin].append(transaction)

        states: dict[str, dict[str, float]] = {}
        for isin, isin_transactions in grouped.items():
            quantity = 0.0
            average_cost = 0.0
            realized_pnl = 0.0

            for transaction in sorted(isin_transactions, key=lambda row: row.timestamp):
                if transaction.action == ActionType.BUY:
                    average_cost = (
                        (average_cost * quantity) + (transaction.price * transaction.quantity)
                    ) / (quantity + transaction.quantity)
                    quantity += transaction.quantity
                else:
                    realized_pnl += (transaction.price - average_cost) * transaction.quantity
                    quantity -= transaction.quantity

            states[isin] = {
                "quantity": quantity,
                "average_cost": average_cost,
                "realized_pnl": realized_pnl,
            }

        return states

    @staticmethod
    def _get_market_prices(isins: list[str], db: Session) -> dict[str, float]:
        prices: dict[str, float] = {}
        for isin in isins:
            latest = db.scalar(
                select(Transaction)
                .where(Transaction.isin == isin)
                .order_by(Transaction.timestamp.desc())
                .limit(1)
            )
            if latest is not None:
                prices[isin] = latest.price
        return prices
