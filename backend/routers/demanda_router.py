from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.config import get_db
from services.auth_service import verificar_admin
from services.demanda_service import obter_radar_demanda

router = APIRouter(
    prefix="/demanda",
    tags=["Radar de Demanda"],
    dependencies=[Depends(verificar_admin)],
)


@router.get("/radar")
def radar_demanda(db: Session = Depends(get_db)) -> dict:
    return obter_radar_demanda(db)
