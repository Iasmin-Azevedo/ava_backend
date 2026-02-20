from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.avaliacao_schema import SubmissaoProva, ResultadoProva
from app.services.avaliacao_service import AvaliacaoService

# Novas importações de Segurança e Models da nossa arquitetura
from app.core.deps import get_current_user
from app.models.user import Usuario
from app.models.aluno import Aluno

router = APIRouter()
service = AvaliacaoService()

@router.post("/submeter", response_model=ResultadoProva, status_code=status.HTTP_200_OK)
async def enviar_prova(
    dados: SubmissaoProva, 
    db: Session = Depends(get_db),
    usuario_logado: Usuario = Depends(get_current_user) # <--- Auth Real: O Token JWT valida o usuário aqui!
):
    """
    Recebe as respostas de uma prova, corrige e gera a pontuação.
    ROTA PROTEGIDA: Apenas usuários logados que possuam perfil de 'Aluno' podem acessar.
    """
    
    # 1. Converte o user_id para aluno_id
    # Buscamos na tabela de alunos se existe um registro vinculado ao UUID deste usuário
    aluno = db.query(Aluno).filter(Aluno.usuario_id == str(usuario_logado.id)).first()
    
    # 2. Trava de Segurança: E se um Gestor ou Professor tentar submeter uma prova?
    if not aluno:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado. Apenas perfis de aluno podem submeter avaliações."
        )
        
    # 3. Passa o ID real do ALUNO para o service processar a nota
    try:
        resultado = await service.processar_prova(db, aluno.id, dados)
        return resultado
        
    except Exception as e:
        # Captura erros de regra de negócio (ex: "Prova já respondida", "Prova fora do prazo")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )