import io

import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.enums.action import ActionType
from app.models.transaction import Transaction
from app.schemas.transaction import RowErrorOut, UploadReportOut

REQUIRED_COLUMNS = (
    "transaction_id",
    "client_id",
    "isin",
    "action",
    "quantity",
    "price",
    "timestamp",
)

COLUMN_ALIASES: dict[str, str] = {
    "clientid": "client_id",
    "transactionid": "transaction_id",
}


class IngestionService:
    @staticmethod
    def process_upload(file_bytes: bytes, db: Session) -> UploadReportOut:
        df = IngestionService._read_excel(file_bytes)
        df = IngestionService._normalize_dataframe(df)

        existing_ids = set(db.scalars(select(Transaction.transaction_id)).all())
        seen_in_file: set[str] = set()

        errors: list[RowErrorOut] = []
        valid_rows: list[Transaction] = []

        for index, row in df.iterrows():
            excel_row = int(index) + 2
            row_errors = IngestionService._validate_row(
                row=row,
                excel_row=excel_row,
                existing_ids=existing_ids,
                seen_in_file=seen_in_file,
            )

            if row_errors:
                errors.extend(row_errors)
                continue

            transaction_id = str(row["transaction_id"]).strip()
            seen_in_file.add(transaction_id)

            valid_rows.append(
                Transaction(
                    transaction_id=transaction_id,
                    client_id=str(row["client_id"]).strip(),
                    isin=str(row["isin"]).strip(),
                    action=ActionType(str(row["action"]).strip().lower()),
                    quantity=float(row["quantity"]),
                    price=float(row["price"]),
                    timestamp=pd.to_datetime(row["timestamp"]).to_pydatetime(),
                )
            )

        if valid_rows:
            db.add_all(valid_rows)
            db.commit()

        processed = len(df)
        inserted = len(valid_rows)
        skipped = processed - inserted

        return UploadReportOut(
            processed=processed,
            inserted=inserted,
            skipped=skipped,
            errors=errors,
        )

    @staticmethod
    def _read_excel(file_bytes: bytes) -> pd.DataFrame:
        try:
            df = pd.read_excel(io.BytesIO(file_bytes), engine="openpyxl")
        except Exception as exc:
            raise ValueError(f"Unable to parse Excel file: {exc}") from exc

        if df.empty:
            raise ValueError("Excel file contains no data rows")

        return df

    @staticmethod
    def _normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
        normalized = df.copy()
        normalized.columns = [
            str(column).strip().lower().replace(" ", "_") for column in normalized.columns
        ]
        normalized.columns = [
            COLUMN_ALIASES.get(column, column) for column in normalized.columns
        ]

        missing_columns = [
            column for column in REQUIRED_COLUMNS if column not in normalized.columns
        ]
        if missing_columns:
            missing = ", ".join(missing_columns)
            raise ValueError(f"Missing required columns: {missing}")

        for column in ("transaction_id", "client_id", "isin", "action"):
            normalized[column] = normalized[column].apply(
                lambda value: str(value).strip() if pd.notna(value) else value
            )

        normalized["action"] = normalized["action"].apply(
            lambda value: str(value).strip().lower() if pd.notna(value) else value
        )

        return normalized

    @staticmethod
    def _validate_row(
        row: pd.Series,
        excel_row: int,
        existing_ids: set[str],
        seen_in_file: set[str],
    ) -> list[RowErrorOut]:
        errors: list[RowErrorOut] = []
        transaction_id = (
            str(row["transaction_id"]).strip()
            if pd.notna(row["transaction_id"])
            else None
        )

        def add_error(reason: str) -> None:
            errors.append(
                RowErrorOut(
                    row=excel_row,
                    transaction_id=transaction_id,
                    reason=reason,
                )
            )

        for field in REQUIRED_COLUMNS:
            if pd.isna(row[field]) or (
                isinstance(row[field], str) and not str(row[field]).strip()
            ):
                add_error(f"Missing required field: {field}")
                return errors

        if transaction_id in seen_in_file:
            add_error("Duplicate transaction_id in upload file")
            return errors

        if transaction_id in existing_ids:
            add_error("Duplicate transaction_id")
            return errors

        try:
            quantity = float(row["quantity"])
        except (TypeError, ValueError):
            add_error("Quantity must be a number")
            return errors

        if quantity <= 0:
            add_error("Quantity must be > 0")
            return errors

        try:
            price = float(row["price"])
        except (TypeError, ValueError):
            add_error("Price must be a number")
            return errors

        if price <= 0:
            add_error("Price must be > 0")
            return errors

        action_value = str(row["action"]).strip().lower()
        try:
            ActionType(action_value)
        except ValueError:
            add_error("Action must be 'buy' or 'sell'")
            return errors

        try:
            pd.to_datetime(row["timestamp"])
        except (TypeError, ValueError):
            add_error("Timestamp must be a valid datetime")
            return errors

        return errors
