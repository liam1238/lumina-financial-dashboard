from collections import defaultdict
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.enums import ActionType, Severity, ViolationType
from app.models.transaction import Transaction
from app.schemas.violation import ViolationOut
from app.services.portfolio_service import PortfolioService


class ViolationService:
    @staticmethod
    def get_violations(client_id: str, db: Session) -> list[ViolationOut]:
        transactions = list(
            db.scalars(
                select(Transaction)
                .where(Transaction.client_id == client_id)
                .order_by(Transaction.timestamp)
            ).all()
        )
        if not transactions:
            return []

        violations: list[ViolationOut] = []
        violations.extend(ViolationService._check_short_selling(transactions))
        violations.extend(ViolationService._check_concentration_risk(client_id, db))
        violations.extend(ViolationService._check_day_trading(transactions))
        return violations

    @staticmethod
    def count_by_severity(violations: list[ViolationOut]) -> dict[str, int]:
        counts = {"error": 0, "warning": 0}
        for violation in violations:
            counts[violation.severity.value] += 1
        return counts

    @staticmethod
    def _check_short_selling(transactions: list[Transaction]) -> list[ViolationOut]:
        grouped: dict[str, list[Transaction]] = defaultdict(list)
        for transaction in transactions:
            grouped[transaction.isin].append(transaction)

        violations: list[ViolationOut] = []
        for isin in sorted(grouped):
            quantity = 0.0
            for transaction in sorted(grouped[isin], key=lambda row: row.timestamp):
                if transaction.action == ActionType.BUY:
                    quantity += transaction.quantity
                    continue

                held_quantity = quantity
                if transaction.quantity > held_quantity:
                    violations.append(
                        ViolationOut(
                            type=ViolationType.SHORT_SELLING,
                            severity=Severity.ERROR,
                            isin=isin,
                            message=(
                                f"Sell of {transaction.quantity:g} exceeds held quantity "
                                f"{held_quantity:g} on {transaction.timestamp.date()}."
                            ),
                        )
                    )
                quantity -= transaction.quantity

        return violations

    @staticmethod
    def _check_concentration_risk(client_id: str, db: Session) -> list[ViolationOut]:
        portfolio = PortfolioService.get_portfolio(client_id, db)
        if portfolio is None or portfolio.total_market_value <= 0:
            return []

        violations: list[ViolationOut] = []
        for holding in portfolio.holdings:
            share = holding.market_value / portfolio.total_market_value
            if share > 0.50:
                pct = round(share * 100)
                violations.append(
                    ViolationOut(
                        type=ViolationType.CONCENTRATION_RISK,
                        severity=Severity.WARNING,
                        isin=holding.isin,
                        message=f"{holding.isin} is {pct}% of portfolio value (> 50%).",
                    )
                )

        return violations

    @staticmethod
    def _check_day_trading(transactions: list[Transaction]) -> list[ViolationOut]:
        grouped: dict[str, list[Transaction]] = defaultdict(list)
        for transaction in transactions:
            grouped[transaction.isin].append(transaction)

        violations: list[ViolationOut] = []
        for isin in sorted(grouped):
            isin_transactions = sorted(grouped[isin], key=lambda row: row.timestamp)
            max_pairs = 0

            for index, start_transaction in enumerate(isin_transactions):
                window_end = start_transaction.timestamp + timedelta(hours=24)
                buys = 0
                sells = 0

                for transaction in isin_transactions[index:]:
                    if transaction.timestamp > window_end:
                        break
                    if transaction.action == ActionType.BUY:
                        buys += 1
                    else:
                        sells += 1

                max_pairs = max(max_pairs, min(buys, sells))

            if max_pairs > 3:
                violations.append(
                    ViolationOut(
                        type=ViolationType.DAY_TRADING,
                        severity=Severity.WARNING,
                        isin=isin,
                        message=(
                            f"{max_pairs} buy/sell pairs for {isin} within a rolling "
                            "24-hour window (> 3)."
                        ),
                    )
                )

        return violations
