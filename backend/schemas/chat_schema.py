from typing import Literal

from pydantic import BaseModel, Field

from schemas.veiculo_schema import VeiculoResponse


class MensagemHistorico(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    mensagem: str
    historico: list[MensagemHistorico] = Field(default_factory=list)


class ChatResponse(BaseModel):
    resposta: str
    veiculos_encontrados: list[VeiculoResponse]
    lead_capturado: bool = False


class VoiceChatResponse(BaseModel):
    transcricao: str
    resposta: str
    audio_base64: str
    veiculos_encontrados: list[VeiculoResponse]
    lead_capturado: bool = False
