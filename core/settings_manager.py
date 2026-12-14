import json
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path("vitalis.db")


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS configuracoes (
        chave TEXT PRIMARY KEY,
        valor TEXT
    )""")
    return c


def obter_config(chave: str, padrao: str = "") -> str:
    with _conn() as c:
        row = c.execute("SELECT valor FROM configuracoes WHERE chave = ?", (chave,)).fetchone()
    return row["valor"] if row else padrao


def salvar_config(chave: str, valor: str) -> None:
    with _conn() as c:
        c.execute(
            "INSERT INTO configuracoes (chave, valor) VALUES (?, ?) ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor",
            (chave, str(valor)),
        )


def exportar_backup_json() -> str:
    tabelas = ["medidas", "exercicios", "corridas", "perfil", "ciclos_treino", "configuracoes"]
    dados = {"app": "Valkyrie APP", "exportado_em": datetime.now().isoformat(), "dados": {}}
    with _conn() as c:
        for tab in tabelas:
            try:
                rows = c.execute(f"SELECT * FROM {tab}").fetchall()
                dados["dados"][tab] = [dict(r) for r in rows]
            except sqlite3.OperationalError:
                dados["dados"][tab] = []
    destino = Path(f"valkyrie_backup_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
    destino.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(destino.resolve())
