from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.models.base import Base

class Aluno(Base):
    __tablename__ = "alunos"
    
    id = Column(Integer, primary_key=True, index=True)
    # AJUSTADO: String(36) para bater com o UUID da tabela usuarios
    usuario_id = Column(String(36), ForeignKey("usuarios.id"), unique=True)
    turma_id = Column(Integer) # No futuro, pode virar ForeignKey("turmas.id")
    ano_escolar = Column(Integer)
    nivel_risco = Column(String(20), default="BAIXO")
    
    # NOVO: Campos da Especificação (Seção 5.4 e 7)
    nivel_proficiencia_atual = Column(String(50), default="Em avaliação")
    ativo = Column(Boolean, default=True) # Soft Delete
    created_at = Column(DateTime, default=datetime.utcnow)
    
    usuario = relationship("Usuario", back_populates="aluno_perfil")
    pontuacao = relationship("PontuacaoGamificacao", back_populates="aluno", uselist=False)

class PontuacaoGamificacao(Base):
    __tablename__ = "gamificacao"
    
    id = Column(Integer, primary_key=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id"), unique=True) # unique=True para ser 1 para 1
    xp_total = Column(Integer, default=0)
    nivel = Column(String(50), default="Novato")
    
    # NOVO: Auditoria para o motor de gamificação
    ultima_atualizacao = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    aluno = relationship("Aluno", back_populates="pontuacao")