import sqlite3
from datetime import date, timedelta
from core.settings_manager import obter_config, salvar_config
from core.workout_cycles import obter_ciclo_ativo

DB_PATH = "vitalis.db"


def _garantir_tabelas() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS registro_diario (
                data TEXT PRIMARY KEY,
                treinou INTEGER DEFAULT 0,
                agua_ml INTEGER DEFAULT 0,
                creatina INTEGER DEFAULT 0
            )
            """
        )


def _registro_hoje() -> dict:
    _garantir_tabelas()
    hoje = date.today().isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT treinou, agua_ml, creatina FROM registro_diario WHERE data = ?",
            (hoje,),
        ).fetchone()
        if not row:
            conn.execute("INSERT INTO registro_diario (data) VALUES (?)", (hoje,))
            return {"data": hoje, "treinou": 0, "agua_ml": 0, "creatina": 0}
        return {"data": hoje, "treinou": row[0], "agua_ml": row[1], "creatina": row[2]}


def alternar_treino_hoje() -> bool:
    reg = _registro_hoje()
    novo = 0 if reg["treinou"] else 1
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("UPDATE registro_diario SET treinou = ? WHERE data = ?", (novo, reg["data"]))
    return bool(novo)


def adicionar_agua(ml: int = 250) -> int:
    reg = _registro_hoje()
    novo = max(0, reg["agua_ml"] + ml)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("UPDATE registro_diario SET agua_ml = ? WHERE data = ?", (novo, reg["data"]))
    return novo


def alternar_creatina() -> bool:
    reg = _registro_hoje()
    novo = 0 if reg["creatina"] else 1
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("UPDATE registro_diario SET creatina = ? WHERE data = ?", (novo, reg["data"]))
    return bool(novo)


def obter_resumo_painel() -> dict:
    reg = _registro_hoje()
    ciclo = obter_ciclo_ativo()
    hoje = date.today()

    # Progresso do ciclo ativo
    if ciclo:
        total_dias = max(1, ciclo.get("duracao_dias", 28))
        restantes = max(0, ciclo.get("dias_restantes", 0))
        concluidos = max(0, total_dias - restantes)
        progresso = min(1.0, concluidos / total_dias)
        fase = ciclo.get("fase", "Fase Ativa")
        data_fim = ciclo.get("data_fim", "--/--")
        expirado = ciclo.get("expirado", False)
    else:
        total_dias, restantes, concluidos, progresso = 28, 28, 0, 0.0
        fase, data_fim, expirado = "Nenhum ciclo gerado", "--/--", False

    # Dias treinados na semana atual (Segunda a Domingo)
    inicio_sem = hoje - timedelta(days=hoje.weekday())
    nomes_dias = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    semana = []
    with sqlite3.connect(DB_PATH) as conn:
        for i in range(7):
            d = (inicio_sem + timedelta(days=i)).isoformat()
            r = conn.execute("SELECT treinou FROM registro_diario WHERE data = ?", (d,)).fetchone()
            semana.append({"dia": nomes_dias[i], "feito": bool(r and r[0]), "hoje": d == hoje.isoformat()})

        # Ultima medida corporal registrada
        peso_atual, bf_atual, rcq_atual = "--", "--", "--"
        try:
            cols = [c[1] for c in conn.execute("PRAGMA table_info(medidas)").fetchall()]
            if cols:
                m = conn.execute("SELECT * FROM medidas ORDER BY rowid DESC LIMIT 1").fetchone()
                if m:
                    dados_m = dict(zip(cols, m))
                    if dados_m.get("peso"):
                        peso_atual = f"{dados_m['peso']} kg"
                    if dados_m.get("gordura") or dados_m.get("bf"):
                        val_bf = dados_m.get("gordura") or dados_m.get("bf")
                        bf_atual = f"{val_bf}%"
                    cintura = dados_m.get("cintura")
                    quadril = dados_m.get("quadril")
                    if cintura and quadril and float(quadril) > 0:
                        rcq_atual = f"{float(cintura) / float(quadril):.2f}"
        except sqlite3.OperationalError:
            pass

    foco_semana = [
        "Treino A • Glúteos & Quadríceps",
        "Treino B • Posteriores & Core",
        "Cardio 5 km • Mobilidade",
        "Treino C • Reforço Glúteos",
        "Treino D • Superiores & Postura",
        "Cardio Longo • Condicionamento",
        "Descanso & Recuperação",
    ]
    meta_agua = int(obter_config("meta_agua_ml", "2500"))

    return {
        "tem_ciclo": bool(ciclo),
        "fase": fase,
        "concluidos": concluidos,
        "restantes": restantes,
        "total_dias": total_dias,
        "progresso": progresso,
        "data_fim": data_fim,
        "expirado": expirado,
        "semana": semana,
        "dias_feitos_semana": sum(1 for s in semana if s["feito"]),
        "treino_hoje": foco_semana[hoje.weekday()],
        "treinou_hoje": bool(reg["treinou"]),
        "agua_ml": reg["agua_ml"],
        "meta_agua": meta_agua,
        "creatina": bool(reg["creatina"]),
        "peso_atual": peso_atual,
        "bf_atual": bf_atual,
        "rcq_atual": rcq_atual,
    }
