from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime # <--- NOVO: DateTime importado
from sqlalchemy.orm import relationship
from datetime import datetime
from app.models.base import Base

class RespostaAluno(Base):
    __tablename__ = "respostas_alunos"
    id = Column(Integer, primary_key=True, index=True) # <--- NOVO: index=True
    aluno_id = Column(Integer, ForeignKey("alunos.id"))
    avaliacao_id = Column(Integer, ForeignKey("avaliacoes.id"))
    questao_id = Column(Integer, ForeignKey("questoes_prova.id"))
    resposta_marcada = Column(String(1))
    acertou = Column(Boolean)
    
    # NOVO: Auditoria (Saber exatamente que horas o aluno entregou pelo 4G)
    data_resposta = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos amarrados perfeitamente
    avaliacao = relationship("Avaliacao", back_populates="respostas_alunos")
    
    # NOVO: Link de volta para a questão (Faz par com a alteração do arquivo de cima)
    questao = relationship("Questao", back_populates="respostas")