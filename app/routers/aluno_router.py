from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_gestor
from app.models.user import Usuario
from app.schemas.user_schema import UserCreate, UserResponse
from app.repositories.user_repository import UserRepository
from app.repositories.aluno_repository import AlunoRepository

router = APIRouter()
user_repo = UserRepository()
aluno_repo = AlunoRepository()

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def criar_aluno(
    user: UserCreate, 
    turma_id: int, 
    ano: int, 
    db: Session = Depends(get_db),
    usuario_logado: Usuario = Depends(get_current_gestor) # Rota protegida: Só Gestor
):
    try:
        # 1. Cria os dados de acesso (O repositório já está fazendo o hash da senha - n posso esquecer)
        novo_user = user_repo.create(db, user)
        
        # 2. Cria o perfil pedagógico e a Gamificação
        aluno_repo.create(db, usuario_id=str(novo_user.id), turma_id=turma_id, ano=ano)
        
        # 3. Confirma as operações no banco de dados de uma só vez (Segura)
        db.commit()
        db.refresh(novo_user)
        
        return novo_user
        
    except Exception as e:
        # Se QUALQUER coisa falhar (ex: erro na gamificação), nada é salvo no banco.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Falha ao cadastrar o aluno. Verifique os dados. Erro: {str(e)}"
        )