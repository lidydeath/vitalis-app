from core.exercise_catalog import CATALOGO_EXERCICIOS
from core.workout_cycles import descrever_bloco, extrair_semanas
from core.workout_rules import (
    BIOTIPOS, OBJETIVOS_TREINO, OPCOES_DISTRIBUICAO, OPCOES_POSTURA,
    PRAZOS_OBJETIVO, SILHUETAS, filtrar_seguros, parametros_fisiologicos,
)


def _montar_ex(ex: dict, series: int, reps: int, param: dict, bloco: dict, idx: int) -> dict:
    fator_total = param["fator_carga"] * (bloco["fator_carga"] / 0.85)
    carga = round(ex["carga_base"] * fator_total)
    s_ef = max(2, series - 1) if bloco["deload"] else (series if idx < 3 else max(3, series - 1))
    rir_atual = bloco["rir"]
    desc_atual = bloco["descanso"]
    if carga > 0:
        s1, s2, s3 = max(2, round(carga * 0.55)), max(3, round(carga * 0.78)), max(4, round(carga * 0.90))
        prog = f"S1: 15x {s1}kg \u2192 S2: 12x {s2}kg \u2192 S3: {reps + 2}x {s3}kg \u2192 Topo: {reps}x {carga}kg"
        resumo = f"\u2022 {ex['nome']} ({s_ef}x{reps} \u2022 {carga}kg)"
    else:
        prog = f"{s_ef} s\u00e9ries de {ex['cadencia']} com alinhamento postural completo"
        resumo = f"\u2022 {ex['nome']} ({s_ef}x \u2022 peso corporal)"
    return {
        "exercicio": ex["nome"], "papel": ex["papel"], "grupo": ex["grupo"],
        "series": s_ef, "reps": reps, "carga_kg": carga, "progressao": prog,
        "cadencia": ex["cadencia"], "rir": rir_atual, "descanso": desc_atual,
        "execucao": ex["execucao"], "substitutos": ex["substitutos"], "resumo_linha": resumo,
    }


def _ajustar_lista_bloco(lista: list, bloco: dict) -> list:
    itens = list(lista)
    if bloco.get("inverter_ordem") and len(itens) >= 2:
        itens[0], itens[1] = itens[1], itens[0]
    if bloco.get("rotacionar_acessorios") and len(itens) >= 4:
        itens[2], itens[3] = itens[3], itens[2]
    return itens


def gerar_treino_cientifico(
    biotipo: str = "Mesomorfo",
    silhueta: str = "Tri\u00e2ngulo Invertido (Ombros > Quadril)",
    fase: str = "Fase 1 \u2022 Base & Adapta\u00e7\u00e3o",
    queixa: str = "Nenhuma",
    objetivo: str = "Recomposi\u00e7\u00e3o Corporal (Perder Gordura + Ganhar Massa)",
    prazo: str = "16 semanas (Transforma\u00e7\u00e3o Estrutural)",
    peso_alvo: str = "56",
    bf_alvo: str = "22",
    postura: str = "Protocolo Global: Protra\u00e7\u00e3o de Ombros + Depress\u00e3o Trocant\u00e9rica + Assimetria",
    foco_distribuicao: str = "Foco Total Inferiores (80% Pernas & Gl\u00fateos / 20% Corretivo Postural)",
    observacoes_meta: str = "",
    semana_atual: int = 1,
) -> dict:
    total_semanas = extrair_semanas(prazo)
    sem_atual = max(1, min(int(semana_atual or 1), total_semanas))
    duracao_dias = total_semanas * 7
    bloco = descrever_bloco(sem_atual, total_semanas)
    param = parametros_fisiologicos(fase, objetivo, prazo, biotipo)

    glut1 = _ajustar_lista_bloco(filtrar_seguros(CATALOGO_EXERCICIOS["gluteos_posteriores"], queixa), bloco)
    glut2 = _ajustar_lista_bloco(filtrar_seguros(CATALOGO_EXERCICIOS.get("gluteos_reforco_unilateral", glut1), queixa), bloco)
    quads = _ajustar_lista_bloco(filtrar_seguros(CATALOGO_EXERCICIOS["quadriceps_inferiores"], queixa), bloco)
    post = filtrar_seguros(CATALOGO_EXERCICIOS.get("postura_corretivos", glut1), queixa)
    sup_eq = filtrar_seguros(CATALOGO_EXERCICIOS.get("superiores_equilibrio", post), queixa)
    core = filtrar_seguros(CATALOGO_EXERCICIOS["core_estabilidade"], queixa)


    p_low = (postura or "").lower()
    if "trocant" in p_low or "hip dips" in p_low or "global" in p_low:
        glut2 = sorted(glut2, key=lambda x: 0 if any(k in x["nome"].lower() for k in ("abdu", "médio", "medio", "unilateral")) else 1)
    if "protra" in p_low or "cifose" in p_low or "global" in p_low:
        post = sorted(post, key=lambda x: 0 if any(k in x["nome"].lower() for k in ("face", "remada", "y-t-w", "escapul", "crucifixo")) else 1)
    if "antevers" in p_low or "lordose" in p_low:
        core = sorted(core, key=lambda x: 0 if any(k in x["nome"].lower() for k in ("dead", "prancha", "pallof")) else 1)

    foco_inf = "80%" in foco_distribuicao or "tri\u00e2ngulo invertido" in silhueta.lower()
    t_a = (glut1[:4] + [core[0]])[:5]
    t_b = (quads[:4] + [core[2 % len(core)]])[:5]
    t_c = (glut2[:4] + [core[1 % len(core)]])[:5]
    t_d = ([glut1[0], glut1[2], quads[2]] + post[:3]) if foco_inf else (sup_eq[:3] + post[:2] + [core[0]])[:6]
    tit_d = (
        "Treino D \u2022 Inferiores Posterior & Postura (6 Exerc\u00edcios)"
        if foco_inf else "Treino D \u2022 Superiores Sim\u00e9tricos & Postura (6 Exerc\u00edcios)"
    )

    sessoes = {
        "Treino A \u2022 Gl\u00fateos & Cadeia Posterior (5 Exerc\u00edcios)": [_montar_ex(e, param["series"], param["reps"], param, bloco, i) for i, e in enumerate(t_a)],
        "Treino B \u2022 Quadr\u00edceps, Posteriores & Core (5 Exerc\u00edcios)": [_montar_ex(e, param["series"], param["reps"], param, bloco, i) for i, e in enumerate(t_b)],
        "Treino C \u2022 Gl\u00fateo M\u00e9dio/M\u00e1ximo & Unilaterais (5 Exerc\u00edcios)": [_montar_ex(e, param["series"], param["reps"], param, bloco, i) for i, e in enumerate(t_c)],
        tit_d: [_montar_ex(e, param["series"], param["reps"], param, bloco, i) for i, e in enumerate(t_d)],
    }
    ks = list(sessoes.keys())
    cronograma = [
        {"dia": "Segunda", "foco": ks[0], "treino": "\n".join(x["resumo_linha"] for x in sessoes[ks[0]])},
        {"dia": "Ter\u00e7a", "foco": ks[1], "treino": "\n".join(x["resumo_linha"] for x in sessoes[ks[1]])},
        {"dia": "Quarta", "foco": "Cardio Estrat\u00e9gico & Mobilidade Postural", "treino": param["cardio_quarta"]},
        {"dia": "Quinta", "foco": ks[2], "treino": "\n".join(x["resumo_linha"] for x in sessoes[ks[2]])},
        {"dia": "Sexta", "foco": ks[3], "treino": "\n".join(x["resumo_linha"] for x in sessoes[ks[3]])},
        {"dia": "S\u00e1bado", "foco": "Condicionamento Aer\u00f3bico & Defini\u00e7\u00e3o", "treino": param["cardio_sabado"]},
        {"dia": "Domingo", "foco": "Descanso Total & Supercompensa\u00e7\u00e3o", "treino": "Recupera\u00e7\u00e3o neuromuscular completa e hidrata\u00e7\u00e3o."},
    ]
    detalhes = [dict(ex, sessao=s.split(" \u2022 ")[0]) for s, lista in sessoes.items() for ex in lista]

    roadmap = []
    for w in range(1, total_semanas + 1):
        bw = descrever_bloco(w, total_semanas)
        pct_carga = round((bw["fator_carga"] / 0.85) * 100)
        roadmap.append({
            "semana": w,
            "bloco": bw["bloco"],
            "titulo": bw["titulo"],
            "intensidade": f"Carga {pct_carga}% \u2022 {bw['rir']} \u2022 Descanso {bw['descanso']}",
            "atual": (w == sem_atual),
        })

    estrategia = [
        f"\u2022 Dura\u00e7\u00e3o do Plano: {total_semanas} Semanas ({duracao_dias} dias) \u2022 Semana Atual: {sem_atual}/{total_semanas} ({bloco['bloco']}).",
        f"\u2022 Objetivo Final: {peso_alvo} kg com {bf_alvo}% de gordura ({objetivo}).",
        f"\u2022 Silhueta & Postura: {silhueta} | {foco_distribuicao} | {postura}.",
        f"\u2022 Evolu\u00e7\u00e3o da Semana {sem_atual}: {bloco['titulo']} ({bloco['rir']} | Descanso {bloco['descanso']}).",
    ]
    if observacoes_meta.strip():
        estrategia.append(f"\u2022 Foco Pessoal: {observacoes_meta.strip()}")

    return {
        "total_semanas": total_semanas, "duracao_dias": duracao_dias, "semana_atual": sem_atual,
        "bloco_atual": f"{bloco['bloco']} \u2022 {bloco['titulo']}", "roadmap": roadmap,
        "objetivo": objetivo, "prazo": prazo, "peso_alvo": peso_alvo, "bf_alvo": bf_alvo,
        "postura": postura, "foco_distribuicao": foco_distribuicao, "observacoes_meta": observacoes_meta,
        "fase": fase, "biotipo": biotipo, "silhueta": silhueta, "queixa": queixa,
        "estrategia": estrategia, "cronograma": cronograma, "detalhes": detalhes,
    }


sugerir_treino = gerar_treino_cientifico
