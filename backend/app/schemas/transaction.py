from pydantic import BaseModel


class RowErrorOut(BaseModel):
    row: int
    transaction_id: str | None = None
    reason: str


class UploadReportOut(BaseModel):
    processed: int
    inserted: int
    skipped: int
    errors: list[RowErrorOut]
