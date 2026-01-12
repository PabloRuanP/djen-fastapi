from fastapi import APIRouter, Query, HTTPException
import sqlite3
import os
from app.db import DB_PATH
from dotenv import load_dotenv

load_dotenv()
EXPECTED_TOKEN = os.getenv("API_TOKEN")

router = APIRouter(prefix="/stats", tags=["Estatísticas"])

@router.get("/")
def get_stats(
    date: str = Query(None, description="Data no formato YYYY-MM-DD"),
    token: str = Query(..., description="Token de autenticação para acessar a API")
):
    # Validação do token
    if not EXPECTED_TOKEN or token != EXPECTED_TOKEN:
        raise HTTPException(status_code=401, detail="Token inválido ou ausente")

    # Consulta no banco
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if date:
        cursor.execute(
            """
            SELECT 
                tribunal, 
                uf, 
                sigla, 
                pagina, 
                count_publicacoes, 
                total_publicacoes, 
                data_referencia, 
                status 
            FROM coletas 
            WHERE data_referencia = ?
            """,
            (date,)
        )
    else:
        cursor.execute(
            """
            SELECT 
                tribunal, 
                uf, 
                sigla, 
                pagina, 
                count_publicacoes, 
                total_publicacoes, 
                data_referencia, 
                status
            FROM coletas ORDER BY data_referencia DESC LIMIT 5 
            """
        )
    rows = cursor.fetchall()
    conn.close()

    return {
        "results": [
            {"tribunal": r[0], "uf": r[1], "sigla": r[2], "pagina": r[3], "count": r[4], "total_publicacoes": r[5], "data": r[6], "status": r[7]}
            for r in rows
        ]
    }
