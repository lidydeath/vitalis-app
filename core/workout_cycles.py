import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path("vitalis.db")

FASES_TREINO = {
    "Fase 1 • Base & Adaptação": {
        "ordem": 1,
        "semanas": 4,
        "fator_carga": 1.00,
        "tempo_sessao": "45 a 55 min",
        "tecnica": "Execução controlada e aprendizado neuromuscular (RIR 2)",
    },
    "Fase 2 • Sobrecarga Progressiva (+12% carga)": {
        "ordem": 2,
        "semanas": 6,
        "fator_carga": 1.12,
        "tempo_sessao": "55 a 65 min",
        "tecnica": "Sobrecarga dupla + pico de contração de 1s no topo (RIR 1–2)",
    },
    "Fase 3 • Intensificação & Densidade (+22% carga)": {
        "ordem": 3,
        "semanas": 6,
        "fator_carga": 1.22,
        "tempo_sessao": "60 a 70 min",
        "tecnica": "Rest-Pause na última série do prioritário + excêntrica 4s (RIR 1)",
    },
    "Fase 4 • Choque Hipertrófico (+30% carga)": {
        "ordem": 4,
        "semanas": 4,
        "fator_carga": 1.30,
        "tempo_sessao": "60 a 75 min",
        "tecnica": "Drop-set mecânico na série topo + descanso reduzido em 15s (RIR 0–1)",
    },
}


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS ciclos_treino (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fase TEXT, semanas INTEGER, data_inicio TEXT, data_fim TEXT,
        silhueta TEXT, somatotipo TEXT, queixa TEXT,
        prioritario TEXT, primario TEXT, secundario TEXT, ativo INTEGER DEFAULT 1
    )""")
    return c

def proxima_fase(fase_atual: str) -> str:
    chaves = list(FASES_TREINO.keys())
    if fase_atual in chaves:
        idx = chaves.index(fase_atual)
        return chaves[min(idx + 1, len(chaves) - 1)]
    return chaves[0]


def salvar_ciclo(fase: str, silhueta: str, somatotipo: str, queixa: str, prioritario: str, primario: str, secundario: str) -> dict:
    info = FASES_TREINO.get(fase, list(FASES_TREINO.values())[0])
    semanas = info["semanas"]
    inicio = date.today()
    fim = inicio + timedelta(weeks=semanas)
    with _conn() as c:
        c.execute("UPDATE ciclos_treino SET ativo = 0")
        c.execute(
            """INSERT INTO ciclos_treino
               (fase, semanas, data_inicio, data_fim, silhueta, somatotipo, queixa, prioritario, primario, secundario, ativo)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
            (fase, semanas, inicio.isoformat(), fim.isoformat(), silhueta, somatotipo, queixa, prioritario, primario, secundario),
        )
    return obter_ciclo_ativo()


def obter_ciclo_ativo() -> dict | None:
    with _conn() as c:
        row = c.execute("SELECT * FROM ciclos_treino WHERE ativo = 1 ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        return None
    dados = dict(row)
    fim = date.fromisoformat(dados["data_fim"])
    dias_restantes = (fim - date.today()).days
    dados["dias_restantes"] = dias_restantes
    dados["expirado"] = dias_restantes <= 0
    dados["proxima_fase"] = proxima_fase(dados["fase"])
    return dados

def proxima_fase(fase_atual: str) -> str:
    chaves = list(FASES_TREINO.keys())
    if fase_atual in chaves:
        idx = chaves.index(fase_atual)
        return chaves[min(idx + 1, len(chaves) - 1)]
    return chaves[0]


def salvar_ciclo(fase: str, silhueta: str, somatotipo: str, queixa: str, prioritario: str, primario: str, secundario: str) -> dict:
    info = FASES_TREINO.get(fase, list(FASES_TREINO.values())[0])
    semanas = info["semanas"]
    inicio = date.today()
    fim = inicio + timedelta(weeks=semanas)
    with _conn() as c:
        c.execute("UPDATE ciclos_treino SET ativo = 0")
        c.execute(
            """INSERT INTO ciclos_treino
               (fase, semanas, data_inicio, data_fim, silhueta, somatotipo, queixa, prioritario, primario, secundario, ativo)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
            (fase, semanas, inicio.isoformat(), fim.isoformat(), silhueta, somatotipo, queixa, prioritario, primario, secundario),
        )
    return obter_ciclo_ativo()


def obter_ciclo_ativo() -> dict | None:
    with _conn() as c:
        row = c.execute("SELECT * FROM ciclos_treino WHERE ativo = 1 ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        return None
    dados = dict(row)
    fim = date.fromisoformat(dados["data_fim"])
    dias_restantes = (fim - date.today()).days
    dados["dias_restantes"] = dias_restantes
    dados["expirado"] = dias_restantes <= 0
    dados["proxima_fase"] = proxima_fase(dados["fase"])
    return dados
