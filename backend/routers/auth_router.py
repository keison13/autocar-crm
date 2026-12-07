from secrets import compare_digest

from fastapi import APIRouter, HTTPException, status

from schemas.auth_schema import LoginRequest
from services.auth_service import (
    ADMIN_PASSWORD,
    ADMIN_USER,
    criar_token_admin,
)

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login")
def login(payload: LoginRequest) -> dict[str, str]:
    usuario_valido = compare_digest(payload.usuario, ADMIN_USER)
    senha_valida = compare_digest(payload.senha, ADMIN_PASSWORD)
    if not usuario_valido or not senha_valida:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "access_token": criar_token_admin(payload.usuario),
        "token_type": "bearer",
    }
