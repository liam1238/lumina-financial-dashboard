from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base
from app.enums.action import ActionType
from app.models.transaction import Transaction
from app.services.portfolio_service import PortfolioService

BASE_TIME = datetime(2024, 1, 15, 10, 0, 0)
CLIENT_ID = "TEST01"
ISIN = "US0000000001"


def _create_db() -> Session:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine)()


def _add_transaction(
    db: Session,
    *,
    transaction_id: str,
    action: ActionType,
    quantity: float,
    price: float,
    offset_hours: int = 0,
    client_id: str = CLIENT_ID,
    isin: str = ISIN,
) -> None:
    db.add(
        Transaction(
            transaction_id=transaction_id,
            client_id=client_id,
            isin=isin,
            action=action,
            quantity=quantity,
            price=price,
            timestamp=BASE_TIME + timedelta(hours=offset_hours),
        )
    )


def _seed_wac_scenario(db: Session) -> None:
    _add_transaction(db, transaction_id="T1", action=ActionType.BUY, quantity=10, price=100, offset_hours=0)
    _add_transaction(db, transaction_id="T2", action=ActionType.BUY, quantity=10, price=120, offset_hours=1)
    _add_transaction(db, transaction_id="T3", action=ActionType.SELL, quantity=5, price=130, offset_hours=2)
    db.commit()


def test_weighted_average_cost_quantity_and_realized_pnl() -> None:
    db = _create_db()
    try:
        _seed_wac_scenario(db)

        portfolio = PortfolioService.get_portfolio(CLIENT_ID, db)

        assert portfolio is not None
        assert len(portfolio.holdings) == 1

        holding = portfolio.holdings[0]
        assert holding.isin == ISIN
        assert holding.quantity == 15
        assert holding.average_cost == 110
        assert holding.realized_pnl == 100
        assert portfolio.total_realized_pnl == 100
    finally:
        db.close()


def test_unrealized_pnl_uses_latest_price_proxy() -> None:
    db = _create_db()
    try:
        _seed_wac_scenario(db)

        portfolio = PortfolioService.get_portfolio(CLIENT_ID, db)

        assert portfolio is not None
        holding = portfolio.holdings[0]

        expected_market_price = 130
        expected_unrealized_pnl = (expected_market_price - 110) * 15

        assert holding.market_price == expected_market_price
        assert holding.unrealized_pnl == expected_unrealized_pnl
        assert holding.market_value == expected_market_price * 15
        assert portfolio.total_unrealized_pnl == expected_unrealized_pnl
    finally:
        db.close()
