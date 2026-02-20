from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt
from app.core.config import settings
from slowapi import Limiter
from slowapi.util import get_remote_address

# Configuração do algoritmo bcrypt para hash de senhas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Instância do Limiter para proteção de IP (Rate Limiting)
limiter = Limiter(key_func=get_remote_address)

def criar_token_acesso(data: dict) -> str:
    """
    Gera um JWT assinado usando as configurações seguras do ambiente (settings).
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def get_password_hash(senha: str) -> str:
    """
    Criptografa a senha plana para salvar no banco.
    """
    return pwd_context.hash(senha)

def verificar_senha(senha_plana: str, senha_hash: str) -> bool:
    """
    Compara a senha digitada no login com o hash armazenado.
    """
    return pwd_context.verify(senha_plana, senha_hash)