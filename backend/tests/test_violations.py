from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.base import Base
from app.enums import ActionType, Severity, ViolationType
from app.models.transaction import Transaction
from app.services.violation_service import ViolationService

BASE_TIME = datetime(2024, 2, 1, 9, 0, 0)
CLIENT_ID = "TEST02"
ISIN = "US0000000002"
ISIN_A = "US0000000003"
ISIN_B = "US0000000004"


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
    offset_minutes: int = 0,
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
            timestamp=BASE_TIME + timedelta(hours=offset_hours, minutes=offset_minutes),
        )
    )


def _short_selling_violations(violations: list) -> list:
    return [violation for violation in violations if violation.type == ViolationType.SHORT_SELLING]


def _concentration_violations(violations: list) -> list:
    return [violation for violation in violations if violation.type == ViolationType.CONCENTRATION_RISK]


def _day_trading_violations(violations: list) -> list:
    return [violation for violation in violations if violation.type == ViolationType.DAY_TRADING]


def test_short_selling_detected() -> None:
    db = _create_db()
    try:
        _add_transaction(db, transaction_id="SS1", action=ActionType.BUY, quantity=10, price=100)
        _add_transaction(db, transaction_id="SS2", action=ActionType.SELL, quantity=15, price=110, offset_hours=1)
        db.commit()

        violations = ViolationService.get_violations(CLIENT_ID, db)
        short_selling = _short_selling_violations(violations)

        assert len(short_selling) == 1
        assert short_selling[0].severity == Severity.ERROR
        assert short_selling[0].isin == ISIN
    finally:
        db.close()


def test_valid_sequence_does_not_emit_short_selling() -> None:
    db = _create_db()
    try:
        _add_transaction(db, transaction_id="VS1", action=ActionType.BUY, quantity=10, price=100)
        _add_transaction(db, transaction_id="VS2", action=ActionType.SELL, quantity=5, price=110, offset_hours=1)
        db.commit()

        violations = ViolationService.get_violations(CLIENT_ID, db)
        short_selling = _short_selling_violations(violations)

        assert len(short_selling) == 0
    finally:
        db.close()


def test_concentration_risk_detected_for_single_isin_portfolio() -> None:
    db = _create_db()
    try:
        _add_transaction(db, transaction_id="CR1", action=ActionType.BUY, quantity=100, price=100, isin=ISIN_A)
        db.commit()

        violations = ViolationService.get_violations(CLIENT_ID, db)
        concentration = _concentration_violations(violations)

        assert len(concentration) == 1
        assert concentration[0].severity == Severity.WARNING
        assert concentration[0].isin == ISIN_A
    finally:
        db.close()


def test_diversified_portfolio_has_no_concentration_risk() -> None:
    db = _create_db()
    try:
        _add_transaction(
            db,
            transaction_id="DV1",
            action=ActionType.BUY,
            quantity=50,
            price=100,
            isin=ISIN_A,
        )
        _add_transaction(
            db,
            transaction_id="DV2",
            action=ActionType.BUY,
            quantity=50,
            price=100,
            isin=ISIN_B,
            offset_hours=1,
        )
        db.commit()

        violations = ViolationService.get_violations(CLIENT_ID, db)
        concentration = _concentration_violations(violations)

        assert len(concentration) == 0
    finally:
        db.close()


def test_day_trading_detected_within_rolling_24_hour_window() -> None:
    db = _create_db()
    try:
        transactions = [
            ("DT1", ActionType.BUY, 0, 0),
            ("DT2", ActionType.SELL, 0, 30),
            ("DT3", ActionType.BUY, 1, 0),
            ("DT4", ActionType.SELL, 1, 30),
            ("DT5", ActionType.BUY, 2, 0),
            ("DT6", ActionType.SELL, 2, 30),
            ("DT7", ActionType.BUY, 3, 0),
            ("DT8", ActionType.SELL, 3, 30),
        ]
        for transaction_id, action, offset_hours, offset_minutes in transactions:
            _add_transaction(
                db,
                transaction_id=transaction_id,
                action=action,
                quantity=1,
                price=100,
                offset_hours=offset_hours,
                offset_minutes=offset_minutes,
            )
        db.commit()

        violations = ViolationService.get_violations(CLIENT_ID, db)
        day_trading = _day_trading_violations(violations)

        assert len(day_trading) == 1
        assert day_trading[0].severity == Severity.WARNING
        assert day_trading[0].isin == ISIN
    finally:
        db.close()
