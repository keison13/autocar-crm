from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from database.config import get_db
from schemas.veiculo_schema import (
    StatusUpdate,
    VeiculoCreate,
    VeiculoResponse,
    VeiculoUpdate,
)
from services.auth_service import verificar_admin
from services import veiculo_service

router = APIRouter(prefix="/veiculos", tags=["Veículos"])
UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _imagem_valida(extensao: str, conteudo: bytes) -> bool:
    if extensao in {".jpg", ".jpeg"}:
        return conteudo.startswith(b"\xff\xd8\xff")
    if extensao == ".png":
        return conteudo.startswith(b"\x89PNG\r\n\x1a\n")
    if extensao == ".webp":
        return (
            len(conteudo) >= 12
            and conteudo[:4] == b"RIFF"
            and conteudo[8:12] == b"WEBP"
        )
    return False


@router.post("/", response_model=VeiculoResponse)
def criar_veiculo(
    veiculo: VeiculoCreate,
    db: Session = Depends(get_db),
    _admin: str = Depends(verificar_admin),
) -> VeiculoResponse:
    return veiculo_service.criar_veiculo(db, veiculo)


@router.get("/", response_model=list[VeiculoResponse])
def listar_veiculos(db: Session = Depends(get_db)) -> list[VeiculoResponse]:
    return veiculo_service.listar_veiculos(db)


@router.get("/buscar", response_model=list[VeiculoResponse])
def buscar_veiculos(
    q: str,
    limite: int = 3,
    db: Session = Depends(get_db),
) -> list[VeiculoResponse]:
    return veiculo_service.buscar_veiculos_similares(db, q, limite)


@router.put(
    "/{veiculo_id}",
    response_model=VeiculoResponse,
    dependencies=[Depends(verificar_admin)],
)
def atualizar_veiculo(
    veiculo_id: int,
    dados: VeiculoUpdate,
    db: Session = Depends(get_db),
) -> VeiculoResponse:
    veiculo = veiculo_service.atualizar_veiculo(db, veiculo_id, dados)
    if veiculo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Veículo não encontrado.")
    return veiculo


@router.patch(
    "/{veiculo_id}/status",
    response_model=VeiculoResponse,
    dependencies=[Depends(verificar_admin)],
)
def atualizar_status_veiculo(
    veiculo_id: int,
    dados: StatusUpdate,
    db: Session = Depends(get_db),
) -> VeiculoResponse:
    veiculo = veiculo_service.atualizar_status_veiculo(
        db,
        veiculo_id,
        dados.status,
    )
    if veiculo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Veículo não encontrado.")
    return veiculo


@router.delete(
    "/{veiculo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    dependencies=[Depends(verificar_admin)],
)
def deletar_veiculo(veiculo_id: int, db: Session = Depends(get_db)) -> Response:
    if not veiculo_service.deletar_veiculo(db, veiculo_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Veículo não encontrado.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/upload-foto",
    dependencies=[Depends(verificar_admin)],
)
async def upload_foto(arquivo: UploadFile = File(...)) -> dict[str, str]:
    extensao = Path(arquivo.filename or "").suffix.lower()
    conteudo = await arquivo.read()
    if not _imagem_valida(extensao, conteudo):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Arquivo inválido. Envie uma imagem JPG, JPEG, PNG ou WEBP.",
        )

    nome_arquivo = f"{uuid4().hex}{extensao}"
    caminho = UPLOAD_DIR / nome_arquivo
    caminho.write_bytes(conteudo)
    return {"foto_url": f"http://127.0.0.1:8000/uploads/{nome_arquivo}"}


@router.post(
    "/upload-fotos",
    dependencies=[Depends(verificar_admin)],
)
async def upload_fotos(arquivos: list[UploadFile] = File(...)) -> dict[str, list[str]]:
    if not arquivos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Envie pelo menos uma imagem.",
        )

    imagens: list[tuple[str, bytes]] = []
    for arquivo in arquivos:
        extensao = Path(arquivo.filename or "").suffix.lower()
        conteudo = await arquivo.read()
        if not _imagem_valida(extensao, conteudo):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Arquivo inválido. Envie imagens JPG, JPEG, PNG ou WEBP.",
            )
        imagens.append((extensao, conteudo))

    fotos_urls: list[str] = []
    for extensao, conteudo in imagens:
        nome_arquivo = f"{uuid4().hex}{extensao}"
        caminho = UPLOAD_DIR / nome_arquivo
        caminho.write_bytes(conteudo)
        fotos_urls.append(f"http://127.0.0.1:8000/uploads/{nome_arquivo}")

    return {"fotos_urls": fotos_urls}
