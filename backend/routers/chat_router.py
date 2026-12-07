import json

from fastapi import APIRouter, Depends, File, Form, UploadFile
from pydantic import ValidationError
from sqlalchemy.orm import Session

from ai.llm_service import gerar_resposta_vendedor
from ai.voice_service import gerar_audio_base64, transcrever_audio
from database.config import get_db
from schemas.chat_schema import (
    ChatRequest,
    ChatResponse,
    MensagemHistorico,
    VoiceChatResponse,
)
from schemas.lead_schema import LeadCreate
from services.demanda_service import registrar_consulta
from services.lead_service import criar_lead
from services.veiculo_service import buscar_veiculos_similares

router = APIRouter(prefix="/chat", tags=["Chat IA"])


def _historico_valido(historico: str) -> list[dict[str, str]]:
    try:
        dados = json.loads(historico)
        if not isinstance(dados, list):
            return []
        return [
            mensagem.model_dump()
            for mensagem in (
                MensagemHistorico.model_validate(item) for item in dados[-6:]
            )
        ]
    except (json.JSONDecodeError, ValidationError):
        return []


def montar_consulta_rag(
    mensagem_atual: str,
    historico: list[dict],
) -> str:
    contexto_historico = [
        mensagem["content"]
        for mensagem in historico[-4:]
        if isinstance(mensagem.get("content"), str)
    ]
    return "\n".join([*contexto_historico, mensagem_atual])


def _salvar_lead_se_completo(db: Session, dados: dict | None) -> bool:
    if not dados or not dados.get("nome") or not dados.get("whatsapp"):
        return False
    criar_lead(db, LeadCreate.model_validate(dados))
    return True


@router.post("/texto", response_model=ChatResponse)
def conversar_por_texto(
    payload: ChatRequest,
    db: Session = Depends(get_db),
) -> ChatResponse:
    historico = [mensagem.model_dump() for mensagem in payload.historico[-6:]]
    consulta_rag = montar_consulta_rag(payload.mensagem, historico)
    candidatos = buscar_veiculos_similares(db, consulta_rag, limite=5)
    (
        resposta_ia,
        veiculos_ids,
        lead_dados,
        termo_busca,
        estoque_atendeu,
    ) = gerar_resposta_vendedor(
        payload.mensagem,
        candidatos,
        historico,
    )
    veiculos = [veiculo for veiculo in candidatos if veiculo.id in veiculos_ids]
    registrar_consulta(
        db,
        payload.mensagem,
        termo_busca,
        estoque_atendeu,
        veiculos,
    )
    lead_capturado = _salvar_lead_se_completo(db, lead_dados)
    return ChatResponse(
        resposta=resposta_ia,
        veiculos_encontrados=veiculos,
        lead_capturado=lead_capturado,
    )


@router.post("/voz", response_model=VoiceChatResponse)
async def conversar_por_voz(
    audio: UploadFile = File(...),
    historico: str = Form("[]"),
    db: Session = Depends(get_db),
) -> VoiceChatResponse:
    audio_bytes = await audio.read()
    transcricao = transcrever_audio(audio_bytes, audio.filename or "audio")
    historico_validado = _historico_valido(historico)
    consulta_rag = montar_consulta_rag(transcricao, historico_validado)
    candidatos = buscar_veiculos_similares(db, consulta_rag, limite=5)
    (
        resposta_ia,
        veiculos_ids,
        lead_dados,
        termo_busca,
        estoque_atendeu,
    ) = gerar_resposta_vendedor(
        transcricao,
        candidatos,
        historico_validado,
    )
    veiculos = [veiculo for veiculo in candidatos if veiculo.id in veiculos_ids]
    registrar_consulta(
        db,
        transcricao,
        termo_busca,
        estoque_atendeu,
        veiculos,
    )
    lead_capturado = _salvar_lead_se_completo(db, lead_dados)
    audio_base64 = await gerar_audio_base64(resposta_ia)
    return VoiceChatResponse(
        transcricao=transcricao,
        resposta=resposta_ia,
        audio_base64=audio_base64,
        veiculos_encontrados=veiculos,
        lead_capturado=lead_capturado,
    )
