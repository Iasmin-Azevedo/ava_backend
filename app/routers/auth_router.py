from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.auth_schema import LoginRequest, TokenResponse
from app.services.auth_service import AuthService
from app.core.security import limiter # <--- NOVO: Proteção contra Força Bruta

router = APIRouter()
service = AuthService()

@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute") # <--- NOVO: Limita tentativas de login
def login(
    request: Request, 
    dados: LoginRequest, 
    db: Session = Depends(get_db)
):
    # Capturamos o IP do usuário aqui na borda do sistema para repassar ao Service
    ip_cliente = request.client.host if request.client else "IP Desconhecido"
    
    return service.login(db=db, dados=dados, ip_cliente=ip_cliente)