from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from database.config import get_db
from schemas.lead_schema import LeadCreate, LeadResponse, LeadStatusUpdate
from services import lead_service
from services.auth_service import verificar_admin

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.post("/", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def criar_lead(
    dados: LeadCreate,
    db: Session = Depends(get_db),
) -> LeadResponse:
    return lead_service.criar_lead(db, dados)


@router.get(
    "/",
    response_model=list[LeadResponse],
    dependencies=[Depends(verificar_admin)],
)
def listar_leads(db: Session = Depends(get_db)) -> list[LeadResponse]:
    return lead_service.listar_leads(db)


@router.patch(
    "/{lead_id}/status",
    response_model=LeadResponse,
    dependencies=[Depends(verificar_admin)],
)
def atualizar_status_lead(
    lead_id: int,
    dados: LeadStatusUpdate,
    db: Session = Depends(get_db),
) -> LeadResponse:
    lead = lead_service.atualizar_status_lead(db, lead_id, dados.status)
    if lead is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead não encontrado.",
        )
    return lead


@router.delete(
    "/{lead_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(verificar_admin)],
)
def deletar_lead(lead_id: int, db: Session = Depends(get_db)) -> Response:
    if not lead_service.deletar_lead(db, lead_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead não encontrado.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
