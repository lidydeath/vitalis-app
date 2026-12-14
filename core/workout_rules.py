BIOTIPOS = ["Ectomorfo", "Mesomorfo", "Endomorfo"]
SILHUETAS = [
    "Tri\u00e2ngulo Invertido (Ombros > Quadril)",
    "P\u00eara (Quadril > Ombros)",
    "Ampulheta (Sim\u00e9trica)",
    "Ret\u00e2ngulo (Cintura Reta)",
]
OBJETIVOS_TREINO = [
    "Recomposi\u00e7\u00e3o Corporal (Perder Gordura + Ganhar Massa)",
    "Est\u00e9tica & Simetria (Equilibrar Tri\u00e2ngulo Invertido)",
    "Hipertrofia & Ganho Muscular em Inferiores",
    "Defini\u00e7\u00e3o & Redu\u00e7\u00e3o de Gordura Corporal",
    "For\u00e7a, Postura & Performance Corrida 5K",
]
PRAZOS_OBJETIVO = [
    "4 semanas (Choque & Adapta\u00e7\u00e3o R\u00e1pida)",
    "8 semanas (Mesociclo Cl\u00e1ssico)",
    "12 semanas (Periodiza\u00e7\u00e3o Completa)",
    "16 semanas (Transforma\u00e7\u00e3o Estrutural)",
    "24 semanas (Consolida\u00e7\u00e3o Avan\u00e7ada)",
]
OPCOES_POSTURA = [
    "Protocolo Global: Protração de Ombros + Depressão Trocantérica + Assimetria",
    "Protração Escapular & Hipercifose (Ombros caídos para frente)",
    "Depressão Trocantérica / Hip Dips (Buraco na lateral do glúteo)",
    "Assimetria Escapular & Pélvica (Postura torta / Desalinhamento lateral)",
    "Anteversão Pélvica & Hiperlordose Lombar (Abdômen projetado / Lombar arqueada)",
    "Retroversão Pélvica (Glúteo achatado / Retificação lombar)",
    "Valgo Dinâmico de Joelho (Joelhos entram ao agachar / Fraqueza glúteo médio)",
    "Alinhamento Padrão (Manutenção postural geral)",
]
OPCOES_DISTRIBUICAO = [
    "Foco Total Inferiores (80% Pernas & Gl\u00fateos / 20% Corretivo Postural)",
    "Prioridade Inferiores (70% Pernas & Gl\u00fateos / 30% Superiores)",
    "Equilibrado (50% Inferiores / 50% Superiores)",
]


def filtrar_seguros(lista: list, queixa: str) -> list:
    q = (queixa or "").lower()
    filtro = (
        "Lombar" if ("lombar" in q or "coluna" in q)
        else ("Joelho" if ("joelho" in q or "condromal" in q)
        else ("Ombro" if "ombro" in q else ""))
    )
    if not filtro:
        return list(lista)
    seguros = [ex for ex in lista if filtro not in ex.get("evitar_em", [])]
    return seguros if len(seguros) >= 3 else list(lista)


def parametros_fisiologicos(fase: str, objetivo: str, prazo: str, biotipo: str) -> dict:
    f_low, o_low = (fase or "").lower(), (objetivo or "").lower()
    p_low, b_low = (prazo or "").lower(), (biotipo or "").lower()
    if "fase 1" in f_low or "base" in f_low:
        series, reps, rir, desc, fator = 3, 12, "RIR 2", "75 a 90s", 0.85
    elif "fase 2" in f_low or "hipertrofia" in f_low or "volume" in f_low:
        series, reps, rir, desc, fator = 4, 10, "RIR 1-2", "90 a 120s", 1.0
    else:
        series, reps, rir, desc, fator = 4, 8, "RIR 0-1", "120 a 150s", 1.12

    if "defini" in o_low or "4 semanas" in p_low:
        desc, reps = "60 a 75s", max(10, reps)
        c_qua = "Cardio HIIT (25 min: 1 min forte / 1 min leve) + Mobilidade Tor\u00e1cica"
        c_sab = "Corrida Cont\u00ednua Zona 2 (35 a 45 min) + Libera\u00e7\u00e3o Miofascial"
    elif "5k" in o_low or "corrida" in o_low:
        c_qua = "Treino de Ritmo 5K (Tiros 6x400m + Educativos Posturais)"
        c_sab = "Rodagem Longa Progressiva (5 a 7 km) + Mobilidade P\u00e9lvica"
    else:
        c_qua = "Cardio Moderado LISS (25 min) + Mobilidade Tor\u00e1cica e Escapular"
        c_sab = "Corrida Leve ou Bike (30 a 35 min) + Alongamento Cadeia Anterior"

    nota = (
        "Tens\u00e3o mec\u00e2nica progressiva com descanso completo."
        if "ectomorfo" in b_low
        else ("Alta densidade metab\u00f3lica para redu\u00e7\u00e3o de gordura." if "endomorfo" in b_low
        else "Sobrecarga tensional nos inferiores + precis\u00e3o postural.")
    )
    return {
        "series": series, "reps": reps, "rir": rir, "descanso": desc,
        "fator_carga": fator, "cardio_quarta": c_qua, "cardio_sabado": c_sab,
        "nota_biotipo": nota,
    }
