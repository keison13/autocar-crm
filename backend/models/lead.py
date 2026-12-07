from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from database.config import Base


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    whatsapp = Column(String, nullable=False)
    veiculo_interesse = Column(String, nullable=True)
    resumo_conversa = Column(Text, nullable=True)
    status = Column(String, default="novo")
    criado_em = Column(DateTime, default=datetime.utcnow)
