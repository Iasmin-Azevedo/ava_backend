from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session

# Importações da nossa arquitetura
from app.core.database import get_db
from app.core.config import settings
from app.models.user import Usuario, UserRole

# Define onde o Swagger e o Frontend devem bater para conseguir o Token.
# Isso faz o botão "Authorize" do Swagger documentado pelo FastAPI funcionar nativamente!
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Usuario:
    """
    Descriptografa o Token, extrai o UUID e busca o usuário no banco.
    Essa é a nossa principal camada de segurança.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais. Token inválido ou expirado.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Descriptografa o token usando a mesma chave secreta e algoritmo
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    # Busca o usuário no banco para garantir que ele ainda existe
    user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if user is None:
        raise credentials_exception
        
    # PROTEÇÃO CRÍTICA (Soft Delete / LGPD): 
    # Se o gestor inativou o aluno ontem, o token dele que dura 24h para de funcionar AGORA!
    if not user.ativo:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Conta suspensa ou inativa.")
        
    return user

# ==========================================
# CONTROLE DE ACESSO BASEADO EM PAPÉIS (RBAC)
# ==========================================

def get_current_gestor(current_user: Usuario = Depends(get_current_user)) -> Usuario:
    """ Trava a porta para qualquer um que não seja Gestor """
    if current_user.role != UserRole.GESTOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Acesso negado. Privilégios de Gestor necessários."
        )
    return current_user

def get_current_professor(current_user: Usuario = Depends(get_current_user)) -> Usuario:
    """ Trava a porta para qualquer um que não seja Professor ou Gestor """
    if current_user.role not in [UserRole.PROFESSOR, UserRole.GESTOR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Acesso negado. Apenas professores e gestores."
        )
    return current_user