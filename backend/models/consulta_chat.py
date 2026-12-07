from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from database.config import Base


class ConsultaChat(Base):
    __tablename__ = "consultas_chat"

    id = Column(Integer, primary_key=True, index=True)
    pergunta = Column(Text, nullable=False)
    termo_normalizado = Column(String, nullable=True)
    teve_match = Column(Boolean, default=False)
    quantidade_encontrada = Column(Integer, default=0)
    criado_em = Column(DateTime, default=datetime.utcnow)
