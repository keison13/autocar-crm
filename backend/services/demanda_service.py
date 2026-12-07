from sqlalchemy import func
from sqlalchemy.orm import Session

from models.consulta_chat import ConsultaChat


def registrar_consulta(
    db: Session,
    pergunta: str,
    termo_normalizado: str | None,
    estoque_atendeu: bool,
    veiculos_encontrados: list,
) -> None:
    if termo_normalizado is None or not termo_normalizado.strip():
        return

    consulta = ConsultaChat(
        pergunta=pergunta,
        termo_normalizado=termo_normalizado.strip(),
        teve_match=estoque_atendeu,
        quantidade_encontrada=len(veiculos_encontrados),
    )
    db.add(consulta)
    db.commit()


def obter_radar_demanda(db: Session) -> dict:
    total_consultas = db.query(func.count(ConsultaChat.id)).scalar() or 0
    total_com_match = (
        db.query(func.count(ConsultaChat.id))
        .filter(ConsultaChat.teve_match.is_(True))
        .scalar()
        or 0
    )
    taxa_atendimento = (
        round(total_com_match / total_consultas * 100, 1)
        if total_consultas
        else 0.0
    )

    termo = func.coalesce(ConsultaChat.termo_normalizado, ConsultaChat.pergunta)
    oportunidades_perdidas = (
        db.query(
            termo.label("termo"),
            func.count(ConsultaChat.id).label("quantidade"),
            func.max(ConsultaChat.criado_em).label("ultima_busca"),
        )
        .filter(ConsultaChat.teve_match.is_(False))
        .group_by(termo)
        .order_by(func.count(ConsultaChat.id).desc())
        .limit(10)
        .all()
    )
    mais_procurados_estoque = (
        db.query(
            termo.label("termo"),
            func.count(ConsultaChat.id).label("quantidade"),
        )
        .filter(ConsultaChat.teve_match.is_(True))
        .group_by(termo)
        .order_by(func.count(ConsultaChat.id).desc())
        .limit(5)
        .all()
    )
    ultimas_buscas_sem_match = (
        db.query(
            ConsultaChat.id,
            ConsultaChat.pergunta,
            ConsultaChat.termo_normalizado,
            ConsultaChat.criado_em,
        )
        .filter(ConsultaChat.teve_match.is_(False))
        .order_by(ConsultaChat.criado_em.desc())
        .limit(10)
        .all()
    )

    return {
        "total_consultas": total_consultas,
        "taxa_atendimento": taxa_atendimento,
        "oportunidades_perdidas": [
            {
                "termo": item.termo,
                "quantidade": item.quantidade,
                "ultima_busca": item.ultima_busca,
            }
            for item in oportunidades_perdidas
        ],
        "mais_procurados_estoque": [
            {"termo": item.termo, "quantidade": item.quantidade}
            for item in mais_procurados_estoque
        ],
        "ultimas_buscas_sem_match": [
            {
                "id": item.id,
                "pergunta": item.pergunta,
                "termo_normalizado": item.termo_normalizado,
                "criado_em": item.criado_em,
            }
            for item in ultimas_buscas_sem_match
        ],
    }
