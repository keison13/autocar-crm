from sqlalchemy.orm import Session

from models.lead import Lead
from schemas.lead_schema import LeadCreate


def criar_lead(db: Session, dados: LeadCreate) -> Lead:
    lead = Lead(**dados.model_dump())
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


def listar_leads(db: Session) -> list[Lead]:
    return db.query(Lead).order_by(Lead.criado_em.desc()).all()


def atualizar_status_lead(
    db: Session,
    lead_id: int,
    novo_status: str,
) -> Lead | None:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if lead is None:
        return None

    lead.status = novo_status
    db.commit()
    db.refresh(lead)
    return lead


def deletar_lead(db: Session, lead_id: int) -> bool:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if lead is None:
        return False

    db.delete(lead)
    db.commit()
    return True
