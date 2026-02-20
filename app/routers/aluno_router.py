from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user_schema import UserCreate, UserResponse
from app.repositories.user_repository import UserRepository
from app.repositories.aluno_repository import AlunoRepository

router = APIRouter()
user_repo = UserRepository()
aluno_repo = AlunoRepository()

@router.post("/", response_model=UserResponse)
def criar_aluno(user: UserCreate, turma_id: int, ano: int, db: Session = Depends(get_db)):
    novo_user = user_repo.create(db, user)
    aluno_repo.create(db, novo_user.id, turma_id, ano)
    return novo_user