from fastapi import APIRouter, Request, BackgroundTasks, status # <--- NOVO: Imports adicionados
from app.core.security import limiter
import time # Apenas para simular a tarefa pesada

router = APIRouter()

# SUA ROTA ORIGINAL (Intacta)
@router.get("/dashboard/gestor")
@limiter.limit("5/minute")
def dashboard_gestor(request: Request):
    return {
        "indicadores": {
            "media_geral": 7.5,
            "risco_critico": 12
        }
    }

# NOVO: Função que simula um processamento matemático pesado no servidor
def gerar_relatorio_pesado(turma_id: int):
    # Aqui vai entrar a sua lógica real de cruzar dados SAEB no futuro
    time.sleep(5) 
    print(f"[BACKGROUND] Relatório da turma {turma_id} finalizado e salvo no banco!")

# NOVO: Rota otimizada para conexões ruins (Assíncrona)
@router.post("/dashboard/gestor/relatorio/{turma_id}", status_code=status.HTTP_202_ACCEPTED)
@limiter.limit("2/minute") # Limite menor porque é rota pesada
def solicitar_relatorio(request: Request, turma_id: int, background_tasks: BackgroundTasks):
    
    # Envia a matemática pesada para segundo plano
    background_tasks.add_task(gerar_relatorio_pesado, turma_id)
    
    # Libera a tela do aplicativo do usuário instantaneamente (0.1 segundos)
    return {
        "status": "processando",
        "mensagem": "O relatório está sendo gerado em segundo plano. Verifique os indicadores em instantes."
    }