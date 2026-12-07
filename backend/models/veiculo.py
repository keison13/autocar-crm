from pgvector.sqlalchemy import Vector
from sqlalchemy import Column, Float, Integer, JSON, String, Text

from database.config import Base


class Veiculo(Base):
    __tablename__ = "veiculos"

    id = Column(Integer, primary_key=True, index=True)
    marca = Column(String, nullable=False, index=True)
    modelo = Column(String, nullable=False, index=True)
    ano = Column(Integer)
    preco = Column(Float)
    status = Column(String, default="disponível")
    detalhes_tecnicos = Column(Text)
    foto_url = Column(String, nullable=True)
    fotos_galeria = Column(JSON, nullable=True, default=list)
    embedding = Column(Vector(768))
