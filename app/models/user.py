from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Enum, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.models.base import Base
import enum
import uuid # <--- NOVO: Importado para gerar IDs seguros

# Mantido o seu padrão excelente de Roles
class UserRole(str, enum.Enum):
    ALUNO = "aluno"
    PROFESSOR = "professor"
    GESTOR = "gestor"

class Usuario(Base):
    __tablename__ = "usuarios"
    
    # NOVO: ID em UUID para segurança extrema (Seção 5.1 da Especificação)
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    senha_hash = Column(String(200), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.ALUNO)
    
    # Auditoria e Soft Delete (LGPD)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow) # <--- NOVO
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow) # <--- NOVO
    
    aluno_perfil = relationship("Aluno", back_populates="usuario", uselist=False)
    logs = relationship("AuditLog", back_populates="usuario")

class AuditLog(Base):
    __tablename__ = "auditoria_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    # AJUSTADO: usuario_id agora é String(36) para conectar perfeitamente com o UUID do Usuario
    usuario_id = Column(String(36), ForeignKey("usuarios.id"), nullable=True)
    acao = Column(String(50)) 
    detalhes = Column(Text)
    ip = Column(String(50))
    data_hora = Column(DateTime, default=datetime.utcnow)
    
    usuario = relationship("Usuario", back_populates="logs")