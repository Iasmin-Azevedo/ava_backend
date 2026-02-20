from sqlalchemy.orm import Session, joinedload 
from app.models.avaliacao import Avaliacao
# Importação da Questao removida se não estiver sendo usada diretamente aqui para manter o arquivo limpo
from app.models.resposta import RespostaAluno

class AvaliacaoRepository:
    def get_avaliacao(self, db: Session, avaliacao_id: int):
        #  Traz a avaliação e as questões atreladas de uma só vez.
        return db.query(Avaliacao).options(
            joinedload(Avaliacao.questoes) 
        ).filter(Avaliacao.id == avaliacao_id).first()

    def salvar_resposta(self, db: Session, aluno_id: int, avaliacao_id: int, questao_id: int, marcada: str, correta: bool):
        resposta = RespostaAluno(
            aluno_id=aluno_id,
            avaliacao_id=avaliacao_id,
            questao_id=questao_id,
            resposta_marcada=marcada,
            acertou=correta
        )
        db.add(resposta)
        
        #  Substitui o commit() por flush().
        # O flush gera o ID e joga pro banco, mas mantém a transação aberta para o Service decidir se faz o commit ou rollback no final.
        db.flush() 
        
        return resposta