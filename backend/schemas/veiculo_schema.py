from pydantic import BaseModel, ConfigDict, Field, field_validator


class VeiculoBase(BaseModel):
    marca: str
    modelo: str
    ano: int
    preco: float
    status: str = "disponível"
    detalhes_tecnicos: str | None = None
    foto_url: str | None = None
    fotos_galeria: list[str] = Field(default_factory=list)


class VeiculoCreate(VeiculoBase):
    pass


class VeiculoResponse(VeiculoBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

    @field_validator("fotos_galeria", mode="before")
    @classmethod
    def normalizar_fotos_galeria(cls, fotos: list[str] | None) -> list[str]:
        return fotos if fotos is not None else []


class VeiculoUpdate(BaseModel):
    marca: str | None = None
    modelo: str | None = None
    ano: int | None = None
    preco: float | None = None
    status: str | None = None
    detalhes_tecnicos: str | None = None
    foto_url: str | None = None
    fotos_galeria: list[str] | None = None


class StatusUpdate(BaseModel):
    status: str
