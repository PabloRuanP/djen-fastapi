from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.collect import run_collection
import threading
import os
from dotenv import load_dotenv
from app.utils import logger
from app.db import get_failed_tribunais
from datetime import date

load_dotenv()
MAIN_HOUR = int(os.getenv("MAIN_SCHEDULER_HOUR", 1))
MAIN_MINUTE = int(os.getenv("MAIN_SCHEDULER_MINUTE", 0))

RETRY_HOUR = int(os.getenv("RETRY_SCHEDULER_HOUR", 12))
RETRY_MINUTE = int(os.getenv("RETRY_SCHEDULER_MINUTE", 0))

scheduler = BackgroundScheduler()
lock = threading.Lock()

def job_wrapper():
    if not lock.acquire(blocking=False):
        logger.info("Execução ignorada — job já em andamento")
        return
    try:
        logger.info(f"Iniciando job diário")
        run_collection()
        logger.info(f"Job diário finalizado")

        # Log da próxima execução programada
        next_run = scheduler.get_job("daily_job").next_run_time
        if next_run:
            logger.info(f"Próxima execução programada para: {next_run}")
    finally:
        lock.release()


def retry_failed_job():
    if not lock.acquire(blocking=False):
        logger.info("Execução ignorada — job de retry já em andamento")
        return
    try:
        logger.info("Iniciando job de retry dos tribunais com falha")

        dt_atual = date.today().strftime('%Y-%m-%d')
        failed_tribunais = get_failed_tribunais(dt_atual)

        for t in failed_tribunais:
            logger.info(f"Tentando novamente coleta do {t['sigla']}")
            try:
                run_collection([t])
            except Exception as e:
                logger.error(f"Falha ao coletar {t['sigla']} no retry: {e}")

        logger.info("Job de retry finalizado")
    finally:
        lock.release()

#def start_scheduler():
#    scheduler.add_job(job_wrapper, CronTrigger(day_of_week='0-4', hour=HOUR, minute=MINUTE), id="daily_job")
#    scheduler.start()
#    logger.info(f"Scheduler ativo. Próxima execução prevista: {scheduler.get_job('daily_job').next_run_time}")

def setup_scheduler():
    """Configura o scheduler sem iniciar fora do ciclo do FastAPI"""
    # Scheduler principal
    scheduler.add_job(job_wrapper, CronTrigger(day_of_week='0-4', hour=MAIN_HOUR, minute=MAIN_MINUTE), id="daily_job",  misfire_grace_time=30)

    # Scheduler secundarioa para tribunais com falha
    scheduler.add_job(retry_failed_job, CronTrigger(day_of_week='0-4', hour=RETRY_HOUR, minute=RETRY_MINUTE), id="retry_failed_job", misfire_grace_time=30)
