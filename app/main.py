# main.py
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
#from app.scheduler import start_scheduler
from app.scheduler import setup_scheduler, scheduler
from app.db import init_db

from app.routes.stats import router as stats_router
from app.routes.healthcheck import router as health_router

app = FastAPI(title="DJEN Automation API")

# Inicializa banco e scheduler
init_db()
#start_scheduler()

# Scheduler será iniciado no evento de startup
@app.on_event("startup")
async def startup_event():
    setup_scheduler()
    scheduler.start()
    print(f"Scheduler iniciado. Próxima execução: {scheduler.get_job('daily_job').next_run_time}")

@app.on_event("shutdown")
async def shutdown_event():
    scheduler.shutdown()
    print("Scheduler desligado")

# Redireciona "/" para "/docs"
@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

# Inclui routers normalmente (eles aparecem no Swagger)
app.include_router(stats_router)
app.include_router(health_router)

# Redireciona acesso direto a /stats, /health e /redoc para /docs
@app.middleware("http")
async def redirect_direct_access(request, call_next):
    path = request.url.path
    # Lista de endpoints que só queremos exibir no docs
    hidden_direct_access = ["/stats", "/health", "/redoc"]
    
    # Se acessar exatamente esses endpoints via GET sem /? etc.
    if path in hidden_direct_access:
        return RedirectResponse(url="/docs")
    
    response = await call_next(request)
    return response