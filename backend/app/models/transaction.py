from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Enum, Float, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.enums.action import ActionType


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    transaction_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    client_id: Mapped[str] = mapped_column(String, nullable=False, index=True)
    isin: Mapped[str] = mapped_column(String, nullable=False, index=True)
    action: Mapped[ActionType] = mapped_column(
        Enum(
            ActionType,
            native_enum=False,
            length=10,
            values_callable=lambda enum: [member.value for member in enum],
        ),
        nullable=False,
    )
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_transactions_quantity_positive"),
        CheckConstraint("price > 0", name="ck_transactions_price_positive"),
        CheckConstraint("action IN ('buy', 'sell')", name="ck_transactions_action_valid"),
        Index("ix_transactions_client_isin_timestamp", "client_id", "isin", "timestamp"),
    )
