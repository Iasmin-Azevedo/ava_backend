from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.user_repository import UserRepository
from app.core.security import verificar_senha, criar_token_acesso
from app.schemas.auth_schema import LoginRequest
from app.models.user import AuditLog # NOVO: Importando o log de auditoria

class AuthService:
    def __init__(self):
        # Mantendo o seu padrão excelente de repositório
        self.user_repo = UserRepository()

    def login(self, db: Session, dados: LoginRequest, ip_cliente: str = "IP Desconhecido"):
        # 1. Busca pelo repositório
        user = self.user_repo.get_by_email(db, dados.email)
        
        # 2. Validação Unificada (Segurança) + Soft Delete (user.ativo)
        if not user or not user.ativo or not verificar_senha(dados.senha, user.senha_hash):
            
            # Grava a tentativa de invasão ou erro de senha
            log_falha = AuditLog(
                acao="LOGIN_FALHA", 
                detalhes=f"Tentativa falha para email: {dados.email}", 
                ip=ip_cliente
            )
            db.add(log_falha)
            db.commit()
            
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Credenciais inválidas ou conta inativa",
                headers={"WWW-Authenticate": "Bearer"}
            )
        
        # 3. Geração do Token JWT (Agora usando o UUID seguro e repassando a role)
        # O value é usado caso user.role seja um Enum
        token = criar_token_acesso(
            data={"sub": str(user.id), "role": user.role.value if hasattr(user.role, 'value') else user.role}
        )
        
        # 4. Auditoria de Sucesso
        log_sucesso = AuditLog(
            usuario_id=str(user.id),
            acao="LOGIN_SUCESSO",
            detalhes="Usuário autenticado com sucesso via API.",
            ip=ip_cliente
        )
        db.add(log_sucesso)
        db.commit()
        
        # 5. Retorna o contrato exigido pelo TokenResponse no Schema
        return {
            "access_token": token, 
            "token_type": "bearer",
            "role": user.role.value if hasattr(user.role, 'value') else user.role,
            "nome": user.nome
        }