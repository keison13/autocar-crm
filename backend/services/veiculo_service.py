from sqlalchemy.orm import Session

from ai.embedding_service import gerar_embedding_texto, gerar_embedding_veiculo
from models.veiculo import Veiculo
from schemas.veiculo_schema import VeiculoCreate, VeiculoUpdate


def criar_veiculo(db: Session, veiculo_data: VeiculoCreate) -> Veiculo:
    veiculo = Veiculo(**veiculo_data.model_dump())
    veiculo.embedding = gerar_embedding_veiculo(
        marca=veiculo_data.marca,
        modelo=veiculo_data.modelo,
        detalhes=veiculo_data.detalhes_tecnicos or "",
    )
    db.add(veiculo)
    db.commit()
    db.refresh(veiculo)
    return veiculo


def listar_veiculos(db: Session) -> list[Veiculo]:
    return db.query(Veiculo).all()


def atualizar_veiculo(
    db: Session,
    veiculo_id: int,
    dados: VeiculoUpdate,
) -> Veiculo | None:
    veiculo = db.query(Veiculo).filter(Veiculo.id == veiculo_id).first()
    if veiculo is None:
        return None

    alteracoes = dados.model_dump(exclude_unset=True)
    for campo, valor in alteracoes.items():
        setattr(veiculo, campo, valor)

    if {"marca", "modelo", "detalhes_tecnicos"}.intersection(alteracoes):
        veiculo.embedding = gerar_embedding_veiculo(
            marca=veiculo.marca,
            modelo=veiculo.modelo,
            detalhes=veiculo.detalhes_tecnicos or "",
        )

    db.commit()
    db.refresh(veiculo)
    return veiculo


def atualizar_status_veiculo(
    db: Session,
    veiculo_id: int,
    novo_status: str,
) -> Veiculo | None:
    veiculo = db.query(Veiculo).filter(Veiculo.id == veiculo_id).first()
    if veiculo is None:
        return None

    veiculo.status = novo_status
    db.commit()
    db.refresh(veiculo)
    return veiculo


def deletar_veiculo(db: Session, veiculo_id: int) -> bool:
    veiculo = db.query(Veiculo).filter(Veiculo.id == veiculo_id).first()
    if veiculo is None:
        return False

    db.delete(veiculo)
    db.commit()
    return True


def buscar_veiculos_similares(
    db: Session,
    consulta: str,
    limite: int = 5,
    distancia_maxima: float = 0.85,
) -> list[Veiculo]:
    vetor_consulta = gerar_embedding_texto(consulta)
    distancia = Veiculo.embedding.cosine_distance(vetor_consulta)
    return (
        db.query(Veiculo)
        .filter(
            Veiculo.embedding.is_not(None),
            Veiculo.status == "disponível",
            distancia <= distancia_maxima,
        )
        .order_by(distancia)
        .limit(limite)
        .all()
    )
