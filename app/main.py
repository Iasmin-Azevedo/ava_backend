from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse           
from fastapi.middleware.gzip import GZipMiddleware  
from fastapi.middleware.cors import CORSMiddleware  
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy.exc import SQLAlchemyError         
import logging                                     

from app.core.security import limiter
from app.core.database import engine
from app.models.base import Base # <--- CORREÇÃO: Importando do lugar certo

# 1. IMPORTAR OS NOVOS ROUTERS
from app.routers import (
    auth_router, 
    aluno_router, 
    dashboard_router, 
    avaliacao_router, 
    ia_router         
)

# 2. IMPORTAR OS NOVOS MODELS (Para criar as tabelas)
from app.models import (
    user, 
    aluno, 
    saeb, 
    avaliacao,    
    resposta,     
    interacao_ia  
)

# Cria todas as tabelas no banco de dados
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AVA MJ Enterprise")

# Configuração de Log para o servidor
logger = logging.getLogger("ava_mj_backend")

# MIDDLEWARES E HANDLERS GLOBAIS


app.add_middleware(GZipMiddleware, minimum_size=500)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Blindagem de Segurança do Banco de Dados
@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Erro Crítico de Banco de Dados: {str(exc)}") 
    return JSONResponse(
        status_code=500,
        content={
            "error": "Erro Interno",
            "message": "Não foi possível processar a requisição. Tente novamente em instantes.",
            "code": "DB_ERROR_500"
        }
    )

# REGISTRO DE ROTAS

app.include_router(auth_router.router, prefix="/auth", tags=["Auth"])
app.include_router(aluno_router.router, prefix="/alunos", tags=["Alunos"])
app.include_router(dashboard_router.router, prefix="/api", tags=["Dashboard"])
app.include_router(avaliacao_router.router, prefix="/provas", tags=["Avaliação"]) 
app.include_router(ia_router.router, prefix="/ia", tags=["Inteligência Artificial"]) 

@app.get("/")
def home():
    return {
        "status": "online", 
        "system": "AVA MJ Backend",
        "features": ["Auth", "Alunos", "Dashboard", "Avaliações", "IA"],
        "optimizations": ["GZip Compression", "Rate Limiting", "DB Error Handling"] 
    }