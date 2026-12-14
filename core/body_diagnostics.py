import math
import sqlite3
from datetime import date
from core.settings_manager import obter_config, salvar_config

DB_PATH = "vitalis.db"

SEXOS_LISTA = ["Feminino", "Masculino"]

BIOTIPOS_LISTA = [
    "Mesomorfo",
    "Ectomorfo",
    "Endomorfo",
    "Ecto-Mesomorfo",
    "Meso-Endomorfo",
]


def _colunas_tabela_medidas(conn: sqlite3.Connection) -> dict:
    info = conn.execute("PRAGMA table_info(medidas)").fetchall()
    return {c[1]: {"notnull": bool(c[3]), "dflt": c[4], "type": (c[2] or "").upper()} for c in info}


def garantir_tabela_medidas() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS medidas ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, peso REAL, peso_kg REAL, "
            "gordura REAL, altura REAL, idade INTEGER, sexo TEXT, biotipo TEXT, "
            "cintura REAL, quadril REAL, ombros REAL, torax REAL, coxa REAL, "
            "panturrilha REAL, braco REAL)"
        )
        existentes = _colunas_tabela_medidas(conn)
        novas = {
            "data": "TEXT", "peso": "REAL", "peso_kg": "REAL", "gordura": "REAL",
            "altura": "REAL", "idade": "INTEGER", "sexo": "TEXT", "biotipo": "TEXT",
            "cintura": "REAL", "quadril": "REAL", "ombros": "REAL", "torax": "REAL",
            "coxa": "REAL", "panturrilha": "REAL", "braco": "REAL",
        }
        for col, tipo in novas.items():
            if col not in existentes:
                conn.execute(f"ALTER TABLE medidas ADD COLUMN {col} {tipo}")


def _to_float(val, padrao: float = 0.0) -> float:
    try:
        s = str(val or "").replace(",", ".").strip()
        return float(s) if s else padrao
    except Exception:
        return padrao


def estimar_bf_antropometrico(sexo: str, altura_cm: float, cintura_cm: float, quadril_cm: float) -> float:
    if altura_cm <= 100 or cintura_cm <= 40:
        return 0.0
    if (sexo or "Feminino").lower().startswith("m"):
        val = cintura_cm - 38.0
        if val <= 10:
            return 0.0
        bf = 86.010 * math.log10(val) - 70.041 * math.log10(altura_cm) + 36.76
        return round(max(6.0, min(45.0, bf)), 1)
    if quadril_cm <= 50:
        return 0.0
    val = cintura_cm + quadril_cm - 33.0
    if val <= 10:
        return 0.0
    bf = 163.205 * math.log10(val) - 97.684 * math.log10(altura_cm) - 78.387
    return round(max(12.0, min(48.0, bf)), 1)


def _valor_para_coluna(col: str, valores: dict):
    mapa_aliases = {
        "peso": valores["peso"],
        "peso_kg": valores["peso"],
        "gordura": valores["gordura"],
        "gordura_pct": valores["gordura"],
        "bf": valores["gordura"],
        "bf_pct": valores["gordura"],
        "altura": valores["altura"],
        "altura_cm": valores["altura"],
        "idade": valores["idade"],
        "sexo": valores["sexo"],
        "biotipo": valores["biotipo"],
        "cintura": valores["cintura"],
        "cintura_cm": valores["cintura"],
        "quadril": valores["quadril"],
        "quadril_cm": valores["quadril"],
        "ombros": valores["ombros"],
        "ombros_cm": valores["ombros"],
        "torax": valores["torax"],
        "torax_cm": valores["torax"],
        "coxa": valores["coxa"],
        "coxa_cm": valores["coxa"],
        "panturrilha": valores["panturrilha"],
        "panturrilha_cm": valores["panturrilha"],
        "braco": valores["braco"],
        "braco_cm": valores["braco"],
        "data": valores["data"],
        "data_registro": valores["data"],
        "criado_em": valores["data"],
    }
    return mapa_aliases.get(col)


def registrar_avaliacao(dados: dict) -> dict:
    garantir_tabela_medidas()
    altura = _to_float(dados.get("altura"), 162.0)
    idade = int(_to_float(dados.get("idade"), 30))
    sexo = (dados.get("sexo") or "Feminino").strip()
    biotipo = (dados.get("biotipo") or "Mesomorfo").strip()
    peso = _to_float(dados.get("peso"), 0.0)
    cintura = _to_float(dados.get("cintura"), 0.0)
    quadril = _to_float(dados.get("quadril"), 0.0)
    ombros = _to_float(dados.get("ombros"), 0.0)
    torax = _to_float(dados.get("torax"), 0.0)
    coxa = _to_float(dados.get("coxa"), 0.0)
    panturrilha = _to_float(dados.get("panturrilha"), 0.0)
    braco = _to_float(dados.get("braco"), 0.0)
    bf = _to_float(dados.get("gordura"), 0.0)
    if bf <= 0 and cintura > 0:
        bf = estimar_bf_antropometrico(sexo, altura, cintura, quadril)

    salvar_config("perfil_altura_cm", str(altura))
    salvar_config("perfil_idade", str(idade))
    salvar_config("perfil_sexo", sexo)
    salvar_config("perfil_biotipo", biotipo)

    hoje = date.today().isoformat()
    valores = {
        "data": hoje, "peso": peso, "gordura": bf, "altura": altura,
        "idade": idade, "sexo": sexo, "biotipo": biotipo, "cintura": cintura,
        "quadril": quadril, "ombros": ombros, "torax": torax, "coxa": coxa,
        "panturrilha": panturrilha, "braco": braco,
    }

    with sqlite3.connect(DB_PATH) as conn:
        cols_info = _colunas_tabela_medidas(conn)
        cols_insert = []
        params = []
        for col, meta in cols_info.items():
            if col == "id":
                continue
            val = _valor_para_coluna(col, valores)
            if val is None and meta["notnull"]:
                if meta["dflt"] is not None:
                    continue
                val = "" if "TEXT" in meta["type"] or "CHAR" in meta["type"] else 0.0
            if val is not None:
                cols_insert.append(col)
                params.append(val)

        placeholders = ", ".join("?" for _ in cols_insert)
        nomes_cols = ", ".join(cols_insert)
        conn.execute(f"INSERT INTO medidas ({nomes_cols}) VALUES ({placeholders})", params)

    return obter_ultima_avaliacao()


def obter_historico_avaliacoes(limite: int = 8) -> list:
    garantir_tabela_medidas()
    with sqlite3.connect(DB_PATH) as conn:
        cols = ["row_id"] + [c[1] for c in conn.execute("PRAGMA table_info(medidas)").fetchall()]
        rows = conn.execute(f"SELECT rowid, * FROM medidas ORDER BY rowid DESC LIMIT {limite}").fetchall()
    resultado = []
    for r in rows:
        d = dict(zip(cols, r))
        if not d.get("peso") and d.get("peso_kg"):
            d["peso"] = d["peso_kg"]
        if not d.get("gordura"):
            for k in ("gordura_pct", "bf", "bf_pct"):
                if d.get(k):
                    d["gordura"] = d[k]
                    break
        if not d.get("cintura") and d.get("cintura_cm"):
            d["cintura"] = d["cintura_cm"]
        if not d.get("quadril") and d.get("quadril_cm"):
            d["quadril"] = d["quadril_cm"]
        resultado.append(d)
    return resultado


def obter_ultima_avaliacao() -> dict:
    hist = obter_historico_avaliacoes(limite=1)
    if hist:
        item = hist[0]
        if not item.get("sexo"):
            item["sexo"] = obter_config("perfil_sexo", "Feminino")
        return item
    return {
        "data": date.today().isoformat(),
        "altura": _to_float(obter_config("perfil_altura_cm", "162"), 162.0),
        "idade": int(_to_float(obter_config("perfil_idade", "30"), 30)),
        "sexo": obter_config("perfil_sexo", "Feminino"),
        "biotipo": obter_config("perfil_biotipo", "Mesomorfo"),
        "peso": 0.0, "gordura": 0.0, "cintura": 0.0, "quadril": 0.0,
        "ombros": 0.0, "torax": 0.0, "coxa": 0.0, "panturrilha": 0.0, "braco": 0.0,
    }


def gerar_diagnostico_fisico(av: dict) -> dict:
    altura = _to_float(av.get("altura"), 162.0)
    idade = int(_to_float(av.get("idade"), 30))
    sexo = av.get("sexo") or obter_config("perfil_sexo", "Feminino")
    eh_masc = sexo.lower().startswith("m")
    biotipo = av.get("biotipo") or "Mesomorfo"
    peso = _to_float(av.get("peso") or av.get("peso_kg"), 0.0)
    bf = _to_float(av.get("gordura"), 0.0)
    cintura = _to_float(av.get("cintura"), 0.0)
    quadril = _to_float(av.get("quadril"), 0.0)
    ombros = _to_float(av.get("ombros"), 0.0)
    coxa = _to_float(av.get("coxa"), 0.0)

    meta_peso = _to_float(obter_config("meta_peso_kg", "56"), 56.0)
    meta_bf = _to_float(obter_config("meta_bf_pct", "22"), 22.0)

    if peso <= 0 or altura <= 0:
        return {"pronto": False}

    alt_m = altura / 100.0
    imc = round(peso / (alt_m ** 2), 1)
    massa_gorda = round(peso * (bf / 100.0), 1) if bf > 0 else 0.0
    massa_magra = round(peso - massa_gorda, 1) if bf > 0 else 0.0
    fator_tmb = 5 if eh_masc else -161
    tmb = round((10 * peso) + (6.25 * altura) - (5 * idade) + fator_tmb)

    rcq = round(cintura / quadril, 2) if (cintura > 0 and quadril > 0) else 0.0
    rcest = round(cintura / altura, 2) if (cintura > 0 and altura > 0) else 0.0
    simetria = round(ombros / quadril, 2) if (ombros > 0 and quadril > 0) else 0.0

    lim_rcq_ok = 0.90 if eh_masc else 0.80
    lim_rcq_mod = 0.95 if eh_masc else 0.85

    if rcq > 0 or rcest > 0:
        if (rcq == 0 or rcq < lim_rcq_ok) and (rcest == 0 or rcest < 0.50):
            saude_status = f"Excelente Prote\u00e7\u00e3o Cardiometab\u00f3lica ({sexo})"
            saude_cor = "#4ADE80"
            saude_txt = f"RCQ ({rcq or '--'} < {lim_rcq_ok:.2f}) e Cintura/Estatura ({rcest or '--'}) dentro da faixa de baixo risco visceral."
        elif (rcq < lim_rcq_mod) and (rcest < 0.54):
            saude_status = f"Sa\u00fade Metab\u00f3lica Moderada ({sexo})"
            saude_cor = "#FBBF24"
            saude_txt = f"RCQ ({rcq or '--'}) / RCEst ({rcest or '--'}) em zona intermedi\u00e1ria; foco em cintura e cardio Zona 2."
        else:
            saude_status = f"Aten\u00e7\u00e3o Abdominal & Visceral ({sexo})"
            saude_cor = "#F87171"
            saude_txt = f"RCQ ({rcq or '--'}) ou RCEst ({rcest or '--'}) elevado; priorizar d\u00e9ficit cal\u00f3rico moderado e consist\u00eancia."
    else:
        saude_status = "Preencha Cintura e Quadril"
        saude_cor = "#38BDF8"
        saude_txt = "Informe cintura e quadril para calcular risco cardiometab\u00f3lico (RCQ e Cintura/Estatura)."

    bf_alto_perf = 15.0 if eh_masc else 23.0
    bf_recomp = 20.0 if eh_masc else 28.0

    if bf > 0:
        pct_magra = round((massa_magra / peso) * 100, 1)
        if bf <= bf_alto_perf:
            perf_status = "Alta Prontid\u00e3o Atl\u00e9tica & Corrida"
            perf_txt = f"Massa magra de {massa_magra} kg ({pct_magra}%). Excelente rela\u00e7\u00e3o peso/pot\u00eancia para evoluir cargas e ritmo 5K."
        elif bf <= bf_recomp:
            perf_status = "Boa Base para Recomposi\u00e7\u00e3o"
            perf_txt = f"Massa magra de {massa_magra} kg ({pct_magra}%). Ideal para hipertrofia de inferiores enquanto reduz {round(max(0.0, massa_gorda - (meta_peso * meta_bf / 100)), 1)} kg de gordura."
        else:
            perf_status = "Foco em Condicionamento & D\u00e9ficit"
            perf_txt = f"Massa magra de {massa_magra} kg. Priorize prote\u00edna alta (1,8-2,0g/kg) para preservar m\u00fasculo durante a perda de gordura."
    else:
        perf_status = f"IMC {imc} \u2022 TMB {tmb} kcal/dia ({sexo})"
        perf_txt = "Informe o % de gordura (ou cintura + quadril) para separar massa magra e massa gorda."

    if simetria > 0:
        if simetria > 1.12:
            sim_txt = f"Ombros/Quadril: {simetria} (Tri\u00e2ngulo Invertido acentuado \u2022 manter treino 80% inferiores / 20% postura)."
        elif simetria > 1.03:
            sim_txt = f"Ombros/Quadril: {simetria} (Em transi\u00e7\u00e3o harm\u00f4nica \u2022 gl\u00fateos e coxas equilibrando a linha superior)."
        else:
            sim_txt = f"Ombros/Quadril: {simetria} (Silhueta sim\u00e9trica e equilibrada)."
    else:
        sim_txt = "Informe Ombros e Quadril para acompanhar a simetria da silhueta."

    if coxa > 0 and quadril > 0:
        sim_txt += f" Coxa: {coxa} cm | Quadril: {quadril} cm."

    diff_peso = round(peso - meta_peso, 1)
    gordura_alvo_kg = round(meta_peso * (meta_bf / 100.0), 1)
    magra_alvo_kg = round(meta_peso - gordura_alvo_kg, 1)
    if bf > 0:
        diff_gordura = round(massa_gorda - gordura_alvo_kg, 1)
        diff_magra = round(magra_alvo_kg - massa_magra, 1)
        radar_txt = (
            f"Meta ({meta_peso} kg / {meta_bf}% BF = {magra_alvo_kg} kg massa magra + {gordura_alvo_kg} kg gordura): "
            f"{'reduzir ' + str(diff_gordura) + ' kg de gordura' if diff_gordura > 0 else 'gordura dentro da meta'} e "
            f"{'ganhar +' + str(diff_magra) + ' kg de massa magra' if diff_magra > 0 else 'massa magra acima da meta'}."
        )
    else:
        radar_txt = f"Diferen\u00e7a para peso alvo ({meta_peso} kg): {diff_peso:+.1f} kg."

    bio_low = biotipo.lower()
    if "ecto" in bio_low and "meso" not in bio_low:
        bio_dica = "Ectomorfo: priorize super\u00e1vit leve nos dias de inferiores e intervalos de 90-120s para preservar massa magra."
    elif "endo" in bio_low and "meso" not in bio_low:
        bio_dica = "Endomorfo: mantenha carboidratos concentrados no pr\u00e9/p\u00f3s-treino e cardio Zona 2 regular para otimizar sensibilidade \u00e0 insulina."
    else:
        bio_dica = f"{biotipo} ({sexo}): alta resposta hipertr\u00f3fica em gl\u00fateos e coxas com progress\u00e3o de carga semanal e prote\u00edna ajustada."

    return {
        "pronto": True,
        "imc": imc,
        "massa_magra": massa_magra,
        "massa_gorda": massa_gorda,
        "tmb": tmb,
        "rcq": rcq,
        "rcest": rcest,
        "simetria": simetria,
        "saude_status": saude_status,
        "saude_cor": saude_cor,
        "saude_txt": saude_txt,
        "perf_status": perf_status,
        "perf_txt": perf_txt,
        "sim_txt": sim_txt,
        "radar_txt": radar_txt,
        "bio_dica": bio_dica,
    }


def excluir_avaliacao_por_id(row_id: int) -> dict:
    garantir_tabela_medidas()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM medidas WHERE rowid = ?", (int(row_id),))
    return obter_ultima_avaliacao()


def excluir_ultima_avaliacao() -> dict:
    garantir_tabela_medidas()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM medidas WHERE rowid = (SELECT MAX(rowid) FROM medidas)")
    return obter_ultima_avaliacao()


def excluir_todas_avaliacoes() -> dict:
    garantir_tabela_medidas()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM medidas")
    return obter_ultima_avaliacao()


def obter_ultima_medida() -> dict:
    garantir_tabela_medidas()
    with _conectar() as con:
        row = con.execute(
            "SELECT * FROM medidas_corporais ORDER BY data_registro DESC, id DESC LIMIT 1"
        ).fetchone()
    return dict(row) if row else {}
