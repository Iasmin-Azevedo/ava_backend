from sqlalchemy.orm import Session
from app.models.aluno import PontuacaoGamificacao
from app.core.events import event_manager

class GamificacaoService:
    async def processar_xp(self, dados: dict, db: Session):
        aluno_id = dados.get("aluno_id")
        xp_ganho = dados.get("acertos", 0) * 10
        
        # 1. Busca o perfil de gamificação do aluno
        gamificacao = db.query(PontuacaoGamificacao).filter_by(aluno_id=aluno_id).first()
        
        # 2. Correção: Se o aluno não tiver um perfil de gamificação, nós criamos na hora
        if not gamificacao:
            gamificacao = PontuacaoGamificacao(aluno_id=aluno_id, xp_total=0, nivel="Iniciante")
            db.add(gamificacao)
            
        # 3. Adiciona o XP ganho na prova
        gamificacao.xp_total += xp_ganho
        
        # 4. Lógica de Level Up (Expansível no futuro)
        if gamificacao.xp_total > 1000:
            gamificacao.nivel = "Mestre"
        elif gamificacao.xp_total > 500:
            gamificacao.nivel = "Veterano"
            
        # Troquei o db.commit() por db.flush()
        # Preparei o dado, mas deixei o AvaliacaoService dar o "OK" final da transação.
        db.flush()
        
        print(f" [Gamification] Aluno {aluno_id} ganhou {xp_ganho} XP! Nível atual: {gamificacao.nivel}")

# Registra o ouvinte no barramento de eventos
event_manager.subscribe("AVALIACAO_FINALIZADA", GamificacaoService().processar_xp)