import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(os.getenv("FLET_APP_STORAGE_DATA", "."))
BASE_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = BASE_DIR / "vitalis.db"


def get_connection() -> sqlite3.Connection:
    """Abre conexão com o banco SQLite local (Windows ou Android)."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Cria as tabelas essenciais do Valkyrie APP caso ainda não existam."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS perfil (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            sexo TEXT NOT NULL DEFAULT 'Feminino',
            idade INTEGER NOT NULL DEFAULT 34,
            altura_cm REAL NOT NULL DEFAULT 160.0,
            nivel_atividade TEXT NOT NULL DEFAULT 'Moderado (3 a 5 dias/semana)',
            objetivo TEXT NOT NULL DEFAULT 'Recomposição Corporal'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS medidas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            peso_kg REAL NOT NULL,
            pescoco_cm REAL NOT NULL,
            cintura_cm REAL NOT NULL,
            quadril_cm REAL NOT NULL,
            bf_percent REAL NOT NULL,
            massa_magra_kg REAL NOT NULL,
            massa_gorda_kg REAL NOT NULL,
            rcq REAL NOT NULL,
            rce REAL NOT NULL,
            ffmi REAL NOT NULL,
            observacoes TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS ficha_treino (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dia_treino TEXT NOT NULL,
            grupo_muscular TEXT NOT NULL,
            exercicio TEXT NOT NULL,
            series INTEGER NOT NULL,
            repeticoes INTEGER NOT NULL,
            carga_kg REAL NOT NULL,
            observacoes TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS corridas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            distancia_km REAL NOT NULL,
            tempo_min REAL NOT NULL,
            pace_formatado TEXT NOT NULL,
            velocidade_kmh REAL NOT NULL,
            fc_media INTEGER,
            calorias INTEGER
        )
    """)

    cur.execute("INSERT OR IGNORE INTO perfil (id) VALUES (1)")
    conn.commit()
    conn.close()
