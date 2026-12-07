from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LeadCreate(BaseModel):
    nome: str
    whatsapp: str
    veiculo_interesse: str | None = None
    resumo_conversa: str | None = None


class LeadStatusUpdate(BaseModel):
    status: str


class LeadResponse(LeadCreate):
    id: int
    status: str
    criado_em: datetime

    model_config = ConfigDict(from_attributes=True)
