from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.repositories.avaliacao_repository import AvaliacaoRepository
from app.services.ia_service import IAService
from app.services.gamificacao_service import GamificacaoService
from app.schemas.avaliacao_schema import SubmissaoProva

class AvaliacaoService:
    def __init__(self):
        self.repo = AvaliacaoRepository()
        self.ia = IAService()
        self.gamificacao = GamificacaoService()

    async def processar_prova(self, db: Session, aluno_id: int, dados: SubmissaoProva):
        # 1. Busca a avaliação e valida se ela existe
        avaliacao = self.repo.get_avaliacao(db, dados.avaliacao_id)
        if not avaliacao:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="Avaliação não encontrada."
            )

        acertos = 0
        total = len(dados.respostas)

        # 2. Proteção contra erro fatal (Divisão por zero)
        if total == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Nenhuma resposta foi enviada na submissão."
            )

        try:
            # 3. Processamento das respostas
            for resp in dados.respostas:
                questao = next((q for q in avaliacao.questoes if q.id == resp.questao_id), None)
                
                e_correto = False
                if questao and questao.gabarito == resp.alternativa_escolhida:
                    acertos += 1
                    e_correto = True
                
                # IMPORTANTE: O repositório deve fazer apenas db.add() e db.flush() aqui
                self.repo.salvar_resposta(
                    db, 
                    aluno_id, 
                    dados.avaliacao_id, 
                    resp.questao_id, 
                    resp.alternativa_escolhida, 
                    e_correto
                )

            # 4. Cálculo da nota
            nota = (acertos / total) * 10

            # 5. Integrações Externas (IA e Gamificação)
            feedback = self.ia.gerar_feedback(acertos, total)
            await self.gamificacao.processar_xp({"aluno_id": aluno_id, "acertos": acertos}, db)

            # 6. Salva TUDO de uma vez no banco de dados (Transação Blindada)
            db.commit()

            return {
                "total_questoes": total,
                "acertos": acertos,
                "nota": round(nota, 2), # Arredonda para 2 casas decimais
                "mensagem_ia": feedback
            }

        except Exception as e:
            # Se QUALQUER coisa der errado (ex: Gamificação falhar), apaga o que foi feito no loop
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Falha ao processar a avaliação. Tente novamente. Erro: {str(e)}"
            )