import json
import sqlite3
from pathlib import Path

DB_PATH = Path("vitalis.db")

SILHUETAS = {
    "Triângulo / Pera (Ginoide)": "Quadril mais largo que ombros. Prioriza deltoide lateral e dorsais para simetria superior, mantendo tensão controlada em inferiores.",
    "Triângulo Invertido (V-Taper)": "Ombros/costas mais largos que quadril. Foca alta sobrecarga em glúteos e coxas com manutenção superior.",
    "Oval / Maçã (Androide)": "Maior volume central. Prioriza multiarticulares de alto gasto metabólico e fortalecimento profundo do core.",
    "Retângulo (Tipo H)": "Ombros, cintura e quadril alinhados. Combina deltoide lateral, dorsal e glúteo médio para desenhar curvatura X.",
    "Ampulheta (Tipo X)": "Proporção equilibrada entre ombros e quadril. Distribuição harmônica focada na queixa específica.",
}

SOMATOTIPOS = {
    "Ectomorfo": {"descanso": "150 a 180s", "metodo": "Tensão mecânica pura, básicos pesados e volume enxuto (10–14 séries/sem) para preservar recuperação."},
    "Mesomorfo": {"descanso": "90 a 120s", "metodo": "Sobrecarga dupla (faixa de 8–12 reps) com volume moderado-alto (14–18 séries/sem) e alta resposta hipertrófica."},
    "Endomorfo": {"descanso": "60 a 90s", "metodo": "Alta densidade metabólica, controle excêntrico rigoroso e pirâmide crescente para maximizar gasto energético."},
}

QUEIXAS = [
    "Glúteo caído / falta de projeção superior",
    "Ombros estreitos / afinar visual da cintura",
    "Flacidez ou falta de definição nas coxas",
    "Flacidez no tríceps (tchauzinho)",
    "Abdômen saliente / falta de firmeza no core",
    "Costas fracas / postura curvada",
    "Ganho geral de massa magra e simetria",
]

CATALOGO = {
    "Glúteos": [
        {"nome": "Elevação Pélvica na Barra", "tipo": "Multiarticular", "fator": 0.75, "cadencia": "3-1-1-0", "rir": "RIR 1-2", "bio": "Canelas a 90° no topo, retroversão pélvica e queixo no peito sem hiperestender a lombar.", "subs": "Elevação Pélvica Máquina / Ponte Unilateral"},
        {"nome": "Cadeira Abdutora (Tronco Inclinado)", "tipo": "Isolador", "fator": 0.65, "cadencia": "2-1-1-1", "rir": "RIR 1", "bio": "Incline o tronco 30° à frente para maximizar fibras superiores do glúteo médio e máximo.", "subs": "Abdução no Cabo / Mini-band Lateral"},
        {"nome": "Búlgaro com Halteres (Foco Glúteo)", "tipo": "Multiarticular", "fator": 0.35, "cadencia": "3-0-1-0", "rir": "RIR 2", "bio": "Passo mais longo e tronco levemente inclinado à frente, empurrando o chão pelo calcanhar.", "subs": "Afundo no Smith / Step-up no Banco"},
    ],
    "Posteriores e Coxas": [
        {"nome": "Stiff com Barra ou Halteres", "tipo": "Multiarticular", "fator": 0.55, "cadencia": "3-1-1-0", "rir": "RIR 2", "bio": "Joelhos semibloqueados, quadril empurrando para trás mantendo coluna neutra até alongar posterior.", "subs": "Mesa Flexora / Good Morning"},
        {"nome": "Mesa Flexora", "tipo": "Isolador", "fator": 0.45, "cadencia": "3-1-1-0", "rir": "RIR 1", "bio": "Mantenha o quadril pressionado contra o banco durante toda a flexão sem tirar a pelve.", "subs": "Cadeira Flexora / Flexão Nórdica"},
    ],
    "Quadríceps": [
        {"nome": "Agachamento Livre ou Hack", "tipo": "Multiarticular", "fator": 0.70, "cadencia": "3-1-1-0", "rir": "RIR 2", "bio": "Joelhos acompanhando a ponta dos pés, abdômen travado (bracing) e amplitude máxima sem retroversão.", "subs": "Leg Press 45° / Agachamento Goblet"},
        {"nome": "Cadeira Extensora", "tipo": "Isolador", "fator": 0.50, "cadencia": "2-1-1-1", "rir": "RIR 1", "bio": "Segure 1 segundo no pico de extensão máxima e controle a descida sem soltar o peso.", "subs": "Agachamento Sissy / Passada Curta"},
    ],
    "Costas / Dorsais": [
        {"nome": "Puxada Alta Aberta (Pronada)", "tipo": "Multiarticular", "fator": 0.55, "cadencia": "3-1-1-0", "rir": "RIR 1-2", "bio": "Deprima os ombros antes de puxar a barra em direção ao peitoral superior sem balançar o tronco.", "subs": "Barra Fixa Graviton / Puxada Triângulo"},
        {"nome": "Remada Curvada ou Baixa Sentada", "tipo": "Multiarticular", "fator": 0.50, "cadencia": "2-1-1-0", "rir": "RIR 1-2", "bio": "Puxe os cotovelos rentes ao corpo esmagando as escápulas no final da contração.", "subs": "Remada Unilateral Serrote / Remada Cavalinho"},
    ],
    "Ombros (Deltoides)": [
        {"nome": "Elevação Lateral com Halteres", "tipo": "Isolador", "fator": 0.14, "cadencia": "2-1-1-0", "rir": "RIR 1", "bio": "Cotovelos semiflexionados conduzindo o movimento até a linha dos ombros, sem encolher trapézio.", "subs": "Elevação Lateral na Polia / Máquina Lateral"},
        {"nome": "Desenvolvimento com Halteres", "tipo": "Multiarticular", "fator": 0.25, "cadencia": "3-0-1-0", "rir": "RIR 2", "bio": "Cotovelos levemente à frente do tronco (plano escapular), descendo até a linha das orelhas.", "subs": "Desenvolvimento Máquina / Arnold Press"},
    ],
    "Peitoral": [
        {"nome": "Supino Inclinado com Halteres", "tipo": "Multiarticular", "fator": 0.30, "cadencia": "3-1-1-0", "rir": "RIR 2", "bio": "Banco a 30°, escápulas retraídas e cotovelos a 45° do tronco para proteger ombros.", "subs": "Supino Inclinado Máquina / Flexão Inclinada"},
        {"nome": "Crucifixo na Polia ou Peck Deck", "tipo": "Isolador", "fator": 0.35, "cadencia": "2-1-1-1", "rir": "RIR 1", "bio": "Abra os braços até sentir alongamento peitoral controlado e feche sem bater as mãos.", "subs": "Crucifixo Reto com Halteres"},
    ],
    "Braços (Bíceps/Tríceps)": [
        {"nome": "Tríceps Francês ou Testa na Polia", "tipo": "Isolador", "fator": 0.28, "cadencia": "3-1-1-0", "rir": "RIR 1", "bio": "Cotovelos apontados para cima/frente mantendo alongamento máximo da cabeça longa do tríceps.", "subs": "Tríceps Corda / Mergulho no Banco"},
        {"nome": "Rosca Direta na Polia ou Halteres", "tipo": "Isolador", "fator": 0.22, "cadencia": "3-1-1-0", "rir": "RIR 1", "bio": "Cotovelos fixos ao lado do tronco, sem usar impulso lombar na subida.", "subs": "Rosca Martelo / Rosca Scott"},
    ],
    "Core / Abdômen": [
        {"nome": "Prancha Abdominal Isométrica + Bracing", "tipo": "Isolador", "fator": 0.0, "cadencia": "40s isometria", "rir": "Falha técnica", "bio": "Contraia glúteos e puxe o umbigo para dentro ativando o transverso abdominal.", "subs": "Dead Bug / Roda Abdominal"},
        {"nome": "Abdominal Infra na Paralela ou Solo", "tipo": "Isolador", "fator": 0.0, "cadencia": "3-1-1-0", "rir": "RIR 1", "bio": "Faça retroversão pélvica subindo o quadril do apoio, não apenas flexionando pernas.", "subs": "Abdominal Crunch na Polia"},
    ],
}

def _estimar_carga(peso_kg: float, fator: float) -> float:
    if fator <= 0:
        return 0.0
    return float(max(2, round(peso_kg * fator)))


def _montar_piramide(carga_topo: float, series: int) -> str:
    if carga_topo <= 0:
        return f"{series} séries • Peso corporal (foco em cadência e contração máxima)"
    if series >= 4:
        c1, c2, c3 = max(1, round(carga_topo * 0.5)), max(2, round(carga_topo * 0.75)), max(2, round(carga_topo * 0.9))
        return f"S1: 15x {c1}kg → S2: 12x {c2}kg → S3: 10x {c3}kg → S4 (Topo): 8x {int(carga_topo)}kg"
    if series == 3:
        c1, c2 = max(1, round(carga_topo * 0.65)), max(2, round(carga_topo * 0.85))
        return f"S1: 12x {c1}kg → S2: 10x {c2}kg → S3 (Topo): 8x {int(carga_topo)}kg"
    c1 = max(1, round(carga_topo * 0.75))
    return f"S1: 12x {c1}kg → S2 (Topo): 10x {int(carga_topo)}kg"


def _formatar_lista_dia(exercicios: list) -> str:
    if not exercicios:
        return "-"
    return "\n".join(
        f"• {e['exercicio']} ({e['series']}x{e['repeticoes']}"
        + (f" • {int(e['carga_kg'])}kg)" if e["carga_kg"] > 0 else " • peso corporal)")
        for e in exercicios
    )


def _montar_cronograma(somatotipo: str, plano_ex: list) -> list:
    prio = [e for e in plano_ex if "Prioritário" in e["prioridade"]]
    prim = [e for e in plano_ex if e["prioridade"] == "Primário"]
    sec = [e for e in plano_ex if "Secundário" in e["prioridade"]]
    cardio_quarta = {
        "Endomorfo": "Cardio metab?lico (35–40 min esteira/el?ptico) + Prancha (3x 40s)",
        "Ectomorfo": "Descanso ativo / Mobilidade articular (15 min) + Core leve",
        "Mesomorfo": "Cardio moderado (25–30 min bike/esteira) + Bracing abdominal",
    }.get(somatotipo, "Cardio moderado (30 min) + Abdômen")

    dias = [
        ("Segunda", "Treino A • Prioritário", prio),
        ("Terça", "Treino B • Primário", prim),
        ("Quarta", "Cardio & Core", []),
        ("Quinta", "Treino C • Reforço", prio[:2]),
        ("Sexta", "Treino D • Secundário", sec + prim[:1]),
        ("Sábado", "Condicionamento", []),
        ("Domingo", "Descanso Total", []),
    ]
    tabela = []
    for dia, foco, lista in dias:
        if lista:
            desc = _formatar_lista_dia(lista)
        elif dia == "Quarta":
            desc = cardio_quarta
        elif dia == "Sábado":
            desc = "Corrida leve ou bike (20–30 min) + Alongamento"
        else:
            desc = "Recuperação muscular completa e supercompensação"
        tabela.append({"dia": dia, "foco": foco, "treino": desc, "itens": lista})
    return tabela


def gerar_sugestao_treino(
    silhueta: str, somatotipo: str, queixa: str,
    prioritario: str, primario: str, secundario: str,
    peso_kg: float, fase: str = "Fase 1 • Base & Adaptação",
) -> dict:
    from core.workout_cycles import FASES_TREINO
    info_sil = SILHUETAS.get(silhueta, "")
    info_som = SOMATOTIPOS.get(somatotipo, SOMATOTIPOS["Mesomorfo"])
    info_fase = FASES_TREINO.get(fase, list(FASES_TREINO.values())[0])
    fator_fase = info_fase["fator_carga"]
    niveis = [
        ("Prioritário (MAV)", prioritario, 4 if somatotipo != "Ectomorfo" else 3),
        ("Primário", primario, 3),
        ("Secundário (MEV)", secundario, 2),
    ]
    plano_ex = []
    for tag, grupo, num_series in niveis:
        itens = CATALOGO.get(grupo, [])
        limite = len(itens) if "Prioritário" in tag else min(2, len(itens))
        for item in itens[:limite]:
            carga = round(_estimar_carga(peso_kg, item["fator"]) * fator_fase) if item["fator"] > 0 else 0.0
            plano_ex.append({
                "dia_treino": f"Sugest?o • {tag.split()[0]}",
                "grupo_muscular": grupo, "prioridade": tag, "exercicio": item["nome"],
                "series": num_series, "repeticoes": 8 if carga > 0 else 15, "carga_kg": float(carga),
                "progressao": _montar_piramide(float(carga), num_series),
                "cadencia": item["cadencia"], "rir": item["rir"],
                "descanso": info_som["descanso"], "bio": item["bio"], "subs": item["subs"],
            })
    return {
        "fase": fase, "semanas": info_fase["semanas"],
        "tempo_sessao": info_fase["tempo_sessao"], "tecnica_fase": info_fase["tecnica"],
        "estrategia_silhueta": info_sil, "metodo_somatotipo": info_som["metodo"],
        "descanso_padrao": info_som["descanso"], "queixa": queixa,
        "exercicios": plano_ex, "cronograma": _montar_cronograma(somatotipo, plano_ex),
    }
