from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.insight import InsightOut
from app.schemas.portfolio import ClientSummaryOut, PortfolioOut
from app.schemas.violation import ViolationOut
from app.services.insights.factory import generate_insight
from app.services.insights.scoring import compute_health_score
from app.services.portfolio_service import PortfolioService
from app.services.violation_service import ViolationService

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("", response_model=list[ClientSummaryOut])
def list_clients(db: Session = Depends(get_db)) -> list[ClientSummaryOut]:
    return PortfolioService.get_all_clients(db)


@router.get("/{client_id}/portfolio", response_model=PortfolioOut)
def get_client_portfolio(
    client_id: str,
    db: Session = Depends(get_db),
) -> PortfolioOut:
    portfolio = PortfolioService.get_portfolio(client_id, db)
    if portfolio is None:
        raise HTTPException(status_code=404, detail=f"Client '{client_id}' not found")
    return portfolio


@router.get("/{client_id}/violations", response_model=list[ViolationOut])
def get_client_violations(
    client_id: str,
    db: Session = Depends(get_db),
) -> list[ViolationOut]:
    portfolio = PortfolioService.get_portfolio(client_id, db)
    if portfolio is None:
        raise HTTPException(status_code=404, detail=f"Client '{client_id}' not found")
    return ViolationService.get_violations(client_id, db)


@router.get("/{client_id}/insights", response_model=InsightOut)
def get_client_insights(
    client_id: str,
    db: Session = Depends(get_db),
) -> InsightOut:
    portfolio = PortfolioService.get_portfolio(client_id, db)
    if portfolio is None:
        raise HTTPException(status_code=404, detail=f"Client '{client_id}' not found")

    violations = ViolationService.get_violations(client_id, db)
    health_score = compute_health_score(violations, portfolio)
    return generate_insight(portfolio, violations, health_score)
