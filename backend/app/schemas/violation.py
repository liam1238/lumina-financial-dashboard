from pydantic import BaseModel

from app.enums import Severity, ViolationType


class ViolationOut(BaseModel):
    type: ViolationType
    severity: Severity
    isin: str | None = None
    message: str
    details: dict | None = None
