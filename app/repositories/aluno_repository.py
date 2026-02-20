from sqlalchemy.orm import Session
from app.models.aluno import Aluno, PontuacaoGamificacao

class AlunoRepository:
    # AJUSTE: usuario_id agora é str (UUID) para bater com o banco
    def create(self, db: Session, usuario_id: str, turma_id: int, ano: int):
        db_aluno = Aluno(usuario_id=usuario_id, turma_id=turma_id, ano_escolar=ano)
        db.add(db_aluno)
        
        # AJUSTE: Usar flush no lugar de commit. Prepara o dado, gera o ID, mas espera o Router dar o OK final.
        db.flush() 
        
        # Cria gamificação zerada vinculada ao aluno
        gamificacao = PontuacaoGamificacao(aluno_id=db_aluno.id)
        db.add(gamificacao)
        
        # AJUSTE: Flush novamente. 
        db.flush() 
        
        return db_aluno