import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.getenv("SQLITE_DB_PATH", "./data/djen_api_data.db")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS coletas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tribunal TEXT NOT NULL,
                uf TEXT,
                sigla TEXT,
                pagina INTEGER,
                count_publicacoes INTEGER,
                total_publicacoes INTEGER,
                data_referencia DATE NOT NULL,
                status TEXT DEFAULT 'ok',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(tribunal, sigla, data_referencia)
            )
        """)

def exists_coleta(tribunal, sigla, data_referencia):
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id FROM coletas WHERE tribunal=? AND sigla=? AND data_referencia=?
        """, (tribunal, sigla, data_referencia))
        return cursor.fetchone() is not None

def save_coleta(tribunal, uf, sigla, pagina, count, total_publicacoes, data_referencia, status="ok"):
    init_db()
    if exists_coleta(tribunal, sigla, data_referencia):
        return update_coleta(tribunal, uf, sigla, pagina, count, total_publicacoes, data_referencia, status)
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO coletas (tribunal, uf, sigla, pagina, count_publicacoes, total_publicacoes, data_referencia, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (tribunal, uf, sigla, pagina, count, total_publicacoes, data_referencia, status))
        conn.commit()

def update_coleta(tribunal, uf, sigla, pagina, count, total_publicacoes, data_referencia, status="ok"):
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE coletas
            SET uf=?, pagina=?, count_publicacoes=?, total_publicacoes=?, status=?, updated_at=CURRENT_TIMESTAMP
            WHERE tribunal=? AND sigla=? AND data_referencia=?
        """, (uf, pagina, count, total_publicacoes, status, tribunal, sigla, data_referencia))
        conn.commit()



def save_or_update(tribunal, uf, sigla, pagina, count, total_publicacoes, data_referencia, status="ok"):

    if exists_coleta(tribunal, sigla, data_referencia):
        update_coleta(tribunal=tribunal, uf=uf, sigla=sigla, pagina=pagina, count=count, total_publicacoes=total_publicacoes, data_referencia=data_referencia, status=status)
    else:
        save_coleta(tribunal=tribunal, uf=uf, sigla=sigla, pagina=pagina, count=count, total_publicacoes=total_publicacoes, data_referencia=data_referencia, status=status)


def get_failed_tribunais(data_referencia):
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT tribunal, uf, sigla FROM coletas WHERE data_referencia=? AND status='fail'
        """, (data_referencia,))
        rows = cursor.fetchall()
        # transforma em lista de dicionários para compatibilidade com run_collection
        return [{"tribunal": r[0], "uf": r[1], "sigla": r[2]} for r in rows]