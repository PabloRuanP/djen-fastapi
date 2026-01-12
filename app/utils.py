import time
import requests
import os
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

MAX_RETRIES = int(os.getenv("MAX_RETRIES", 8))
LOG_PATH = os.getenv("LOG_PATH", "./logs")


# ======================
# CONFIGURAÇÃO DE LOGGER
# ======================

class InfoFilter(logging.Filter):
    """Permite apenas logs de WARNING/ERROR/CRITICAL no console."""
    def filter(self, record):
        # Mostra no console apenas WARNING, ERROR e CRITICAL
        if record.levelno >= logging.WARNING:
            return True
        # Mas também permite mensagens manuais contendo palavras-chave úteis
        return any(keyword in record.getMessage() for keyword in ["Iniciando coleta", "última página"])


def logger_config():
    os.makedirs(LOG_PATH, exist_ok=True)

    logger = logging.getLogger("djen_logger")
    logger.setLevel(logging.INFO)  # Nível base

    formatter = logging.Formatter(
        "%(asctime)s - [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    # --- Handler de arquivo: grava TUDO ---
    log_file = os.path.join(LOG_PATH, f"collect.log")
    file_handler = RotatingFileHandler(
        log_file, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    # --- Handler de console: filtra ---
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)
    console_handler.addFilter(InfoFilter())

    # Evita adicionar handlers duplicados
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger


# Instância global do logger
logger = logger_config()


# ======================
# FUNÇÕES DE UTILIDADE
# ======================

def build_url(base, tribunal, pagina, dt):
    return (
        f"{base}?pagina={pagina}&itensPorPagina=100"
        f"&siglaTribunal={tribunal}"
        f"&dataDisponibilizacaoInicio={dt}"
        f"&dataDisponibilizacaoFim={dt}"
    )


def fetch_with_retry(url):
    """Faz requisição HTTP com tentativas e logs."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, timeout=20)
            response.raise_for_status()
            logger.info(f"[SUCCESS] {url}")
            return response
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as e:
            logger.warning(f"[FAIL] {url} - Attempt {attempt}/{MAX_RETRIES} - {e}")
            if attempt < MAX_RETRIES:
                time.sleep(2 ** attempt)
            else:
                logger.error(f"URL {url} failed after {MAX_RETRIES} retries")
                return None
