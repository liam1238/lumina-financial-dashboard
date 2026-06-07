from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.transaction import UploadReportOut
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("/upload", response_model=UploadReportOut)
async def upload_transactions(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> UploadReportOut:
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="File must be an .xlsx spreadsheet")

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    try:
        return IngestionService.process_upload(file_bytes, db)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
