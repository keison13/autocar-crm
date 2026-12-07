import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from secrets import compare_digest

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

ADMIN_USER = os.getenv("ADMIN_USER")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
JWT_SECRET = os.getenv("JWT_SECRET")

if not ADMIN_USER or not ADMIN_PASSWORD or not JWT_SECRET:
    raise RuntimeError("ADMIN_USER, ADMIN_PASSWORD e JWT_SECRET devem estar configurados.")

bearer_scheme = HTTPBearer(auto_error=False)


def criar_token_admin(usuario: str) -> str:
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": usuario,
        "iat": agora,
        "exp": agora + timedelta(hours=12),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def verificar_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticação necessária.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=["HS256"],
        )
        usuario = payload.get("sub")
        if not isinstance(usuario, str) or not compare_digest(usuario, ADMIN_USER):
            raise jwt.InvalidTokenError("Token de administrador inválido.")
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    return usuario
