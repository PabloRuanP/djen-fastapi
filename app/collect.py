import time
from datetime import date
from app.utils import fetch_with_retry, logger, build_url
from app.db import save_or_update
import os
from dotenv import load_dotenv

load_dotenv()
URL_BASE = 'https://comunicaapi.pje.jus.br/api/v1/comunicacao'


TRIBUNAIS = [
    {"tribunal": "TJ", "uf": "AM", "sigla": "TJAM"},
    {"tribunal": "TJ", "uf": "AP", "sigla": "TJAP"},
    {"tribunal": "TJ", "uf": "BA", "sigla": "TJBA"},
    {"tribunal": "TJ", "uf": "CE", "sigla": "TJCE"},
    {"tribunal": "TJ", "uf": "DF", "sigla": "TJDFT"},
    {"tribunal": "TJ", "uf": "MA", "sigla": "TJMA"},
    {"tribunal": "TJ", "uf": "MG", "sigla": "TJMG"},
    {"tribunal": "TJ", "uf": "MS", "sigla": "TJMS"},
    {"tribunal": "TJ", "uf": "MT", "sigla": "TJMT"},
    {"tribunal": "TJ", "uf": "PA", "sigla": "TJPA"},
    {"tribunal": "TJ", "uf": "PB", "sigla": "TJPB"},
    {"tribunal": "TJ", "uf": "PR", "sigla": "TJPR"},
    {"tribunal": "TJ", "uf": "PI", "sigla": "TJPI"},
    {"tribunal": "TJ", "uf": "PE", "sigla": "TJPE"},
    {"tribunal": "TJ", "uf": "RO", "sigla": "TJRO"},
    {"tribunal": "TJ", "uf": "RS", "sigla": "TJRS"},
    {"tribunal": "TJ", "uf": "SC", "sigla": "TJSC"},
    {"tribunal": "TJ", "uf": "SE", "sigla": "TJSE"},
    {"tribunal": "TJ", "uf": "SP", "sigla": "TJSP"},
    {"tribunal": "TJ", "uf": "RR", "sigla": "TJRR"},
    {"tribunal": "TJ", "uf": "AC", "sigla": "TJAC"},
    {"tribunal": "TJ", "uf": "GO", "sigla": "TJGO"},
    {"tribunal": "TJ", "uf": "RJ", "sigla": "TJRJ"},
    {"tribunal": "TJ", "uf": "AL", "sigla": "TJAL"},
    {"tribunal": "TJ", "uf": "RN", "sigla": "TJRN"},
    {"tribunal": "TJ", "uf": "ES", "sigla": "TJES"},
    {"tribunal": "TJ", "uf": "TO", "sigla": "TJTO"},
    
    {"tribunal": "TRF1", "uf": "", "sigla": "TRF1"},
    {"tribunal": "TRF2", "uf": "", "sigla": "TRF2"},
    {"tribunal": "TRF3", "uf": "", "sigla": "TRF3"},
    {"tribunal": "TRF4", "uf": "", "sigla": "TRF4"},
    {"tribunal": "TRF5", "uf": "", "sigla": "TRF5"},
    {"tribunal": "TRF6", "uf": "", "sigla": "TRF6"},
    
    {"tribunal": "TRT1", "uf": "", "sigla": "TRT1"},
    {"tribunal": "TRT2", "uf": "", "sigla": "TRT2"},
    {"tribunal": "TRT3", "uf": "", "sigla": "TRT3"},
    {"tribunal": "TRT4", "uf": "", "sigla": "TRT4"},
    {"tribunal": "TRT5", "uf": "", "sigla": "TRT5"},
    {"tribunal": "TRT6", "uf": "", "sigla": "TRT6"},
    {"tribunal": "TRT7", "uf": "", "sigla": "TRT7"},
    {"tribunal": "TRT8", "uf": "", "sigla": "TRT8"},
    {"tribunal": "TRT9", "uf": "", "sigla": "TRT9"},
    {"tribunal": "TRT10", "uf": "", "sigla": "TRT10"},
    {"tribunal": "TRT11", "uf": "", "sigla": "TRT11"},
    {"tribunal": "TRT12", "uf": "", "sigla": "TRT12"},
    {"tribunal": "TRT13", "uf": "", "sigla": "TRT13"},
    {"tribunal": "TRT14", "uf": "", "sigla": "TRT14"},
    {"tribunal": "TRT15", "uf": "", "sigla": "TRT15"},
    {"tribunal": "TRT16", "uf": "", "sigla": "TRT16"},
    {"tribunal": "TRT17", "uf": "", "sigla": "TRT17"},
    {"tribunal": "TRT18", "uf": "", "sigla": "TRT18"},
    {"tribunal": "TRT19", "uf": "", "sigla": "TRT19"},
    {"tribunal": "TRT20", "uf": "", "sigla": "TRT20"},
    {"tribunal": "TRT21", "uf": "", "sigla": "TRT21"},
    {"tribunal": "TRT22", "uf": "", "sigla": "TRT22"},
    {"tribunal": "TRT23", "uf": "", "sigla": "TRT23"},
    {"tribunal": "TRT24", "uf": "", "sigla": "TRT24"},
    
    {"tribunal": "TST", "uf": "", "sigla": "TST"},
    {"tribunal": "CNJ", "uf": "", "sigla": "CNJ"},
    {"tribunal": "CJF", "uf": "", "sigla": "CJF"},
    {"tribunal": "SEEU", "uf": "", "sigla": "SEEU"},
    {"tribunal": "STJ", "uf": "", "sigla": "STJ"},
    {"tribunal": "STM", "uf": "", "sigla": "STM"},
    {"tribunal": "TSE", "uf": "", "sigla": "TSE"},
    {"tribunal": "PJeCor", "uf": "", "sigla": "PJeCor"},
    {"tribunal": "CSJT", "uf": "", "sigla": "CSJT"},
    #{"tribunal": "STF", "uf": "", "sigla": "STF"},
    
    {"tribunal": "TJM", "uf": "SP", "sigla": "TJMSP"},
    {"tribunal": "TJM", "uf": "MG", "sigla": "TJMMG"},
    {"tribunal": "TJM", "uf": "RS", "sigla": "TJMRS"},

    {"tribunal": "TRE", "uf": "AP", "sigla": "TRE-AP"},
    {"tribunal": "TRE", "uf": "AC", "sigla": "TRE-AC"},
    {"tribunal": "TRE", "uf": "PA", "sigla": "TRE-PA"},
    {"tribunal": "TRE", "uf": "PE", "sigla": "TRE-PE"},
    {"tribunal": "TRE", "uf": "AL", "sigla": "TRE-AL"},
    {"tribunal": "TRE", "uf": "BA", "sigla": "TRE-BA"},
    {"tribunal": "TRE", "uf": "MS", "sigla": "TRE-MS"},
    {"tribunal": "TRE", "uf": "GO", "sigla": "TRE-GO"},
    {"tribunal": "TRE", "uf": "ES", "sigla": "TRE-ES"},
    {"tribunal": "TRE", "uf": "SP", "sigla": "TRE-SP"},
    {"tribunal": "TRE", "uf": "SC", "sigla": "TRE-SC"},
    {"tribunal": "TRE", "uf": "AM", "sigla": "TRE-AM"},
    {"tribunal": "TRE", "uf": "CE", "sigla": "TRE-CE"},
    {"tribunal": "TRE", "uf": "DF", "sigla": "TRE-DF"},
    {"tribunal": "TRE", "uf": "MA", "sigla": "TRE-MA"},
    {"tribunal": "TRE", "uf": "MG", "sigla": "TRE-MG"},
    {"tribunal": "TRE", "uf": "MT", "sigla": "TRE-MT"},
    {"tribunal": "TRE", "uf": "PB", "sigla": "TRE-PB"},
    {"tribunal": "TRE", "uf": "PI", "sigla": "TRE-PI"},
    {"tribunal": "TRE", "uf": "PR", "sigla": "TRE-PR"},
    {"tribunal": "TRE", "uf": "RJ", "sigla": "TRE-RJ"},
    {"tribunal": "TRE", "uf": "RN", "sigla": "TRE-RN"},
    {"tribunal": "TRE", "uf": "RO", "sigla": "TRE-RO"},
    {"tribunal": "TRE", "uf": "RR", "sigla": "TRE-RR"},
    {"tribunal": "TRE", "uf": "RS", "sigla": "TRE-RS"},
    {"tribunal": "TRE", "uf": "SE", "sigla": "TRE-SE"},
    {"tribunal": "TRE", "uf": "TO", "sigla": "TRE-TO"},
]

# Delay entre requisições
DELAY_SECONDS = 3

def run_collection(tribunais=None):

    dt_atual = os.getenv("DATA_COLLECT") or date.today().strftime('%Y-%m-%d')

    # Caso não tenha parametros, recebe a lista acima
    if not tribunais:
        tribunais = TRIBUNAIS
    
    for t in tribunais:
        logger.info(f"Iniciando coleta {t['sigla']}")

        # Estados iniciais
        has_error = False
        lower_page = 1
        higher_page = 10000
        ultima_pagina = 0
        total_publicacoes = 0
        last_count = 0


        while lower_page <= higher_page:
            middle_page = (lower_page + higher_page) // 2
            url = build_url(URL_BASE, t["sigla"], middle_page, dt_atual)
            response = fetch_with_retry(url)
            time.sleep(DELAY_SECONDS)

            if not response:
                #logger.error(f"[ERRO] Falha na coleta de {t['sigla']} página {middle_page}")
                # salva registro de falha explícita
                #save_or_update(tribunal=t["tribunal"], uf=t["uf"], sigla=t["sigla"], pagina=0, count=0, total_publicacoes=0, data_referencia=dt_atual, status="fail")
                ultima_pagina = 0
                last_count = 0
                total_publicacoes = 0
                has_error = True
                break 

            data = response.json()
            count = data.get("count", 0)
            last_count = count

            if count == 0:

                if middle_page <= 1:
                    #save_or_update(tribunal=t["tribunal"], uf=t["uf"], sigla=t["sigla"], pagina=ultima_pagina, count=count, total_publicacoes=total_publicacoes, data_referencia=dt_atual, status="ok")
                    #logger.info(f"{t['sigla']}: última página {ultima_pagina}, total {total_publicacoes}")
                    break
                else:
                    higher_page = middle_page - 1
                    continue

            if count < 100:
                is_last_page = True
                for next_offset in range(1, 3):
                    next_url = build_url(URL_BASE, t["sigla"], middle_page + next_offset, dt_atual)
                    next_response = fetch_with_retry(next_url)
                    time.sleep(DELAY_SECONDS)
                    if next_response and next_response.json().get("count", 0) > 0:
                        is_last_page = False
                        break

                if is_last_page:
                    ultima_pagina = middle_page
                    total_publicacoes = count + ((ultima_pagina - 1) * 100)
                    #save_or_update(tribunal=t["tribunal"], uf=t["uf"], sigla=t["sigla"], pagina=ultima_pagina, count=count, total_publicacoes=total_publicacoes, data_referencia=dt_atual, status="ok")
                    #logger.info(f"{t['sigla']}: última página {ultima_pagina}, total {total_publicacoes}")
                    break
                else:
                    lower_page = middle_page + 1
                    continue

            if count == 100:
                next_url = build_url(URL_BASE, t["sigla"], middle_page + 1, dt_atual)
                next_response = fetch_with_retry(next_url)
                time.sleep(DELAY_SECONDS)
                #next_count = next_response.json().get("count", 0) if next_response else 0
                if not next_response:
                    ultima_pagina = 0
                    last_count = 0
                    total_publicacoes = 0
                    has_error = True
                    break 

                next_count = next_response.json().get("count", 0)
                if next_count == 0:
                    ultima_pagina = middle_page
                    total_publicacoes = count + ((ultima_pagina - 1) * 100)
                    #save_or_update(tribunal=t["tribunal"], uf=t["uf"], sigla=t["sigla"], pagina=ultima_pagina, count=count, total_publicacoes=total_publicacoes, data_referencia=dt_atual, status="ok")
                    #logger.info(f"{t['sigla']}: última página {ultima_pagina}, total {total_publicacoes}")
                    break
                else:
                    lower_page = middle_page + 1

        if has_error:
            save_or_update(
                tribunal=t['tribunal'],
                uf=t["uf"],
                sigla=t["sigla"],
                pagina=0,
                count=0,
                total_publicacoes=0,
                data_referencia=dt_atual,
                status="fail"
            )
            logger.error(f"[ERRO] Falha na coleta do {t['sigla']}.")
        else:
            save_or_update(
                tribunal=t["tribunal"], 
                uf=t["uf"], 
                sigla=t["sigla"], 
                pagina=ultima_pagina, 
                count=last_count, 
                total_publicacoes=total_publicacoes, 
                data_referencia=dt_atual, 
                status="ok"
            )
            logger.info(f"{t['sigla']}: última página {ultima_pagina}, total {total_publicacoes}")