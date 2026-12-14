import json
import sqlite3
from datetime import date, timedelta
from core.settings_manager import obter_config, salvar_config
from core.workout_cycles import avancar_semana_ciclo, obter_ciclo_ativo
from core.workout_generator import gerar_treino_cientifico

DB_PATH = "vitalis.db"


def _garantir_tabelas() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS registro_diario (data TEXT PRIMARY KEY, treinou INTEGER DEFAULT 0, agua_ml INTEGER DEFAULT 0, creatina INTEGER DEFAULT 0)"
        )


def _registro_hoje() -> dict:
    _garantir_tabelas()
    hoje = date.today().isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute("SELECT treinou, agua_ml, creatina FROM registro_diario WHERE data = ?", (hoje,)).fetchone()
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


def marcar_treino_hoje_concluido() -> None:
    reg = _registro_hoje()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("UPDATE registro_diario SET treinou = 1 WHERE data = ?", (reg["data"],))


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


def _obter_plano_sincronizado() -> tuple[dict, dict]:
    ciclo = obter_ciclo_ativo()
    raw_plano = obter_config("plano_treino_json", "")
    if not raw_plano and not ciclo:
        return {}, {}

    plano = json.loads(raw_plano) if raw_plano else {}
    sem_ciclo = ciclo.get("semana_atual", 1) if ciclo else plano.get("semana_atual", 1)
    tot_ciclo = ciclo.get("total_semanas", 16) if ciclo else plano.get("total_semanas", 16)

    # Garante que o plano salvo reflita exatamente a semana e duracao do ciclo ativo
    if not plano or plano.get("semana_atual") != sem_ciclo or plano.get("total_semanas") != tot_ciclo:
        prazo_str = plano.get("prazo") or f"{tot_ciclo} semanas (Transforma\u00e7\u00e3o Estrutural)"
        plano = gerar_treino_cientifico(
            biotipo=plano.get("biotipo", obter_config("perfil_biotipo", "Mesomorfo")),
            silhueta=plano.get("silhueta", "Tri\u00e2ngulo Invertido (Ombros > Quadril)"),
            fase=plano.get("fase", ciclo.get("fase", "Fase 1 \u2022 Base & Adapta\u00e7\u00e3o")),
            queixa=plano.get("queixa", ciclo.get("queixa", "Nenhuma")),
            objetivo=plano.get("objetivo", "Recomposi\u00e7\u00e3o Corporal (Perder Gordura + Ganhar Massa)"),
            prazo=prazo_str,
            peso_alvo=plano.get("peso_alvo", obter_config("meta_peso_kg", "56")),
            bf_alvo=plano.get("bf_alvo", obter_config("meta_bf_pct", "22")),
            postura=plano.get("postura", "Protocolo Global: Protra\u00e7\u00e3o de Ombros + Depress\u00e3o Trocant\u00e9rica + Assimetria"),
            foco_distribuicao=plano.get("foco_distribuicao", "Foco Total Inferiores (80% Pernas & Gl\u00fateos / 20% Corretivo Postural)"),
            observacoes_meta=plano.get("observacoes_meta", ""),
            semana_atual=sem_ciclo,
        )
        salvar_config("plano_treino_json", json.dumps(plano, ensure_ascii=False))

    return ciclo, plano


def avancar_semana_e_sincronizar() -> dict:
    ciclo = avancar_semana_ciclo()
    _obter_plano_sincronizado()
    return ciclo


def obter_progresso_player_hoje(total_exercicios: int) -> dict:
    hoje_str = date.today().isoformat()
    raw = obter_config("sessao_player_json", "")
    if raw:
        try:
            st = json.loads(raw)
            if st.get("data") == hoje_str:
                concluidos = [i for i in st.get("concluidos", []) if 0 <= i < total_exercicios]
                return {
                    "data": hoje_str,
                    "idx": min(max(0, int(st.get("idx", 0))), max(0, total_exercicios - 1)),
                    "concluidos": concluidos,
                    "series_feitas": st.get("series_feitas", {}),
                }
        except Exception:
            pass
    return {"data": hoje_str, "idx": 0, "concluidos": [], "series_feitas": {}}


def salvar_progresso_player_hoje(idx: int, concluidos: list, series_feitas: dict) -> None:
    payload = {
        "data": date.today().isoformat(),
        "idx": int(idx),
        "concluidos": sorted(list(set(int(x) for x in concluidos))),
        "series_feitas": {str(k): sorted(list(set(int(s) for s in v))) for k, v in series_feitas.items()},
    }
    salvar_config("sessao_player_json", json.dumps(payload, ensure_ascii=False))


def obter_sessao_treino_hoje() -> dict:
    hoje = date.today()
    ciclo, plano = _obter_plano_sincronizado()
    if not plano:
        plano = gerar_treino_cientifico()

    cron = plano.get("cronograma", [])
    dia_info = cron[hoje.weekday()] if len(cron) > hoje.weekday() else {"foco": "Treino A", "treino": ""}
    foco = dia_info.get("foco", "")
    prefixo = foco.split(" \u2022 ")[0].strip()
    exercicios = [ex for ex in plano.get("detalhes", []) if ex.get("sessao", "").strip() == prefixo]
    prog_player = obter_progresso_player_hoje(len(exercicios))

    return {
        "tem_plano": bool(ciclo),
        "titulo": foco,
        "descricao": dia_info.get("treino", ""),
        "exercicios": exercicios,
        "semana": ciclo.get("semana_atual", plano.get("semana_atual", 1)) if ciclo else plano.get("semana_atual", 1),
        "total_semanas": ciclo.get("total_semanas", plano.get("total_semanas", 16)) if ciclo else plano.get("total_semanas", 16),
        "bloco_atual": ciclo.get("bloco_atual", plano.get("bloco_atual", "Bloco 1")) if ciclo else plano.get("bloco_atual", "Bloco 1"),
        "queixa": plano.get("queixa", "Nenhuma"),
        "progresso_player": prog_player,
    }


def obter_resumo_painel() -> dict:
    reg = _registro_hoje()
    ciclo, plano = _obter_plano_sincronizado()
    hoje = date.today()

    if ciclo:
        total_dias = max(1, ciclo.get("duracao_dias", 112))
        restantes = max(0, ciclo.get("dias_restantes", 0))
        concluidos = max(0, ciclo.get("dias_concluidos", total_dias - restantes))
        progresso = min(1.0, concluidos / total_dias)
        total_semanas = ciclo.get("total_semanas", 16)
        semana_atual = ciclo.get("semana_atual", 1)
        bloco_atual = ciclo.get("bloco_atual", "Bloco 1")
        data_fim = ciclo.get("data_fim", "--/--")
        expirado = ciclo.get("expirado", False)
    else:
        total_dias, restantes, concluidos, progresso = 0, 0, 0, 0.0
        total_semanas, semana_atual, bloco_atual, data_fim, expirado = 0, 1, "Nenhum plano ativo", "--/--", False

    inicio_sem = hoje - timedelta(days=hoje.weekday())
    nomes_dias = ["Seg", "Ter", "Qua", "Qui", "Sex", "S\u00e1b", "Dom"]
    semana = []
    with sqlite3.connect(DB_PATH) as conn:
        for i in range(7):
            d = (inicio_sem + timedelta(days=i)).isoformat()
            r = conn.execute("SELECT treinou FROM registro_diario WHERE data = ?", (d,)).fetchone()
            semana.append({"dia": nomes_dias[i], "feito": bool(r and r[0]), "hoje": d == hoje.isoformat()})

        peso_atual, bf_atual, rcq_atual = "--", "--", "--"
        try:
            cols = [c[1] for c in conn.execute("PRAGMA table_info(medidas)").fetchall()]
            if cols:
                m = conn.execute("SELECT * FROM medidas ORDER BY rowid DESC LIMIT 1").fetchone()
                if m:
                    dm = dict(zip(cols, m))
                    p_val = dm.get("peso") or dm.get("peso_kg")
                    if p_val:
                        peso_atual = f"{p_val} kg"
                    bf_val = dm.get("gordura") or dm.get("bf")
                    if bf_val:
                        bf_atual = f"{bf_val}%"
                    if dm.get("cintura") and dm.get("quadril") and float(dm["quadril"]) > 0:
                        rcq_atual = f"{float(dm['cintura']) / float(dm['quadril']):.2f}"
        except sqlite3.OperationalError:
            pass

    cron = plano.get("cronograma", []) if plano else []
    treino_hoje = cron[hoje.weekday()]["foco"] if len(cron) > hoje.weekday() else "Gere seu plano em Treinos > Treino Inteligente"

    return {
        "tem_ciclo": bool(ciclo), "total_semanas": total_semanas, "semana_atual": semana_atual,
        "bloco_atual": bloco_atual, "concluidos": concluidos, "restantes": restantes,
        "total_dias": total_dias, "progresso": progresso, "data_fim": data_fim, "expirado": expirado,
        "semana": semana, "dias_feitos_semana": sum(1 for s in semana if s["feito"]),
        "treino_hoje": treino_hoje, "treinou_hoje": bool(reg["treinou"]),
        "agua_ml": reg["agua_ml"], "meta_agua": int(obter_config("meta_agua_ml", "2500")),
        "creatina": bool(reg["creatina"]), "peso_atual": peso_atual, "bf_atual": bf_atual, "rcq_atual": rcq_atual,
        "meta_peso": obter_config("meta_peso_kg", "56"), "meta_bf": obter_config("meta_bf_pct", "22"),
    }
