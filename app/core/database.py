from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Engine blindada para MySQL
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,      # Testa se a conexão caiu antes de tentar gravar
    pool_recycle=3600,       # Recicla conexões a cada 1 hora ( MySQL não trava)
    pool_size=5,             # Conexões simultâneas normais
    max_overflow=10          # Conexões extras em pico de acessos
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()