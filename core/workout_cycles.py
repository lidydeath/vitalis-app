import json
import re
from datetime import date, timedelta
from core.settings_manager import obter_config, salvar_config

FASES_TREINO = {
    "Fase 1 \u2022 Base & Adapta\u00e7\u00e3o": {"semanas": 4, "fator": 0.85},
    "Fase 2 \u2022 Hipertrofia & Volume": {"semanas": 8, "fator": 1.00},
    "Fase 3 \u2022 For\u00e7a & Defini\u00e7\u00e3o": {"semanas": 12, "fator": 1.12},
}


def extrair_semanas(prazo: str) -> int:
    m = re.search(r"(\d+)\s*semana", (prazo or "").lower())
    return int(m.group(1)) if m else 16


def descrever_bloco(semana_atual: int, total_semanas: int) -> dict:
    s = max(1, min(semana_atual, max(1, total_semanas)))
    bloco_num = ((s - 1) // 4) + 1
    if bloco_num == 1:
        return {
            "bloco": f"Bloco {bloco_num} (Sem. 1\u20134)",
            "titulo": "Base & Adapta\u00e7\u00e3o Neuromuscular",
            "fator_carga": 0.85 + (s - 1) * 0.03,
            "rir": "RIR 2",
            "descanso": "75 a 90s",
            "inverter_ordem": False,
            "rotacionar_acessorios": False,
            "deload": False,
        }
    if bloco_num == 2:
        return {
            "bloco": f"Bloco {bloco_num} (Sem. 5\u20138)",
            "titulo": "Sobrecarga Tensional & Hipertrofia",
            "fator_carga": 0.98 + (s - 5) * 0.03,
            "rir": "RIR 1-2",
            "descanso": "90 a 120s",
            "inverter_ordem": False,
            "rotacionar_acessorios": False,
            "deload": False,
        }
    if bloco_num == 3:
        is_deload = (s == 9)
        return {
            "bloco": f"Bloco {bloco_num} (Sem. 9\u201312)",
            "titulo": "Deload Ativo & Invers\u00e3o de Ordem" if is_deload else "Invers\u00e3o de Ordem & Intensifica\u00e7\u00e3o",
            "fator_carga": 0.80 if is_deload else (1.06 + (s - 10) * 0.03),
            "rir": "RIR 3 (Recupera\u00e7\u00e3o)" if is_deload else "RIR 1",
            "descanso": "75 a 90s" if is_deload else "90 a 120s",
            "inverter_ordem": True,
            "rotacionar_acessorios": False,
            "deload": is_deload,
        }
    return {
        "bloco": f"Bloco {bloco_num} (Sem. 13\u2013{total_semanas})",
        "titulo": "Pico Est\u00e9tico, Defini\u00e7\u00e3o & Consolida\u00e7\u00e3o",
        "fator_carga": 1.12 + min(0.08, (s - 13) * 0.02),
        "rir": "RIR 0-1",
        "descanso": "60 a 90s",
        "inverter_ordem": True,
        "rotacionar_acessorios": True,
        "deload": False,
    }


def iniciar_ciclo(
    fase: str = "Fase 1 \u2022 Base & Adapta\u00e7\u00e3o",
    queixa: str = "Nenhuma",
    duracao_dias: int = 112,
    total_semanas: int = 16,
    objetivo: str = "",
) -> dict:
    semanas = max(1, total_semanas or (duracao_dias // 7) or 16)
    dias = semanas * 7
    hoje = date.today()
    fim = hoje + timedelta(days=dias)
    info_b = descrever_bloco(1, semanas)
    ciclo = {
        "fase": fase,
        "objetivo": objetivo,
        "queixa": queixa or "Nenhuma",
        "total_semanas": semanas,
        "semana_atual": 1,
        "duracao_dias": dias,
        "data_inicio": hoje.isoformat(),
        "data_fim": fim.strftime("%d/%m/%Y"),
        "data_fim_iso": fim.isoformat(),
        "bloco_atual": f"{info_b['bloco']} \u2022 {info_b['titulo']}",
    }
    salvar_config("ciclo_ativo_json", json.dumps(ciclo, ensure_ascii=False))
    salvar_config("sessao_player_json", "")
    return obter_ciclo_ativo()


def obter_ciclo_ativo() -> dict:
    raw_ciclo = obter_config("ciclo_ativo_json", "")
    raw_plano = obter_config("plano_treino_json", "")
    if not raw_ciclo and not raw_plano:
        return {}

    c = {}
    if raw_ciclo:
        try:
            c = json.loads(raw_ciclo)
        except Exception:
            c = {}

    plano = {}
    if raw_plano:
        try:
            plano = json.loads(raw_plano)
        except Exception:
            plano = {}

    # Se existir plano salvo mas o ciclo nao estava inicializado, reconstroi automaticamente
    if not c and plano:
        semanas_p = int(plano.get("total_semanas") or extrair_semanas(plano.get("prazo", "16 semanas")))
        c = iniciar_ciclo(
            fase=plano.get("fase", "Fase 1 \u2022 Base & Adapta\u00e7\u00e3o"),
            queixa=plano.get("queixa", "Nenhuma"),
            duracao_dias=semanas_p * 7,
            total_semanas=semanas_p,
            objetivo=plano.get("objetivo", ""),
        )

    hoje = date.today()
    semanas = max(1, int(c.get("total_semanas") or plano.get("total_semanas") or 16))
    dias = semanas * 7
    sem_atual = max(1, min(int(c.get("semana_atual") or plano.get("semana_atual") or 1), semanas))

    try:
        d_ini = date.fromisoformat(c.get("data_inicio", hoje.isoformat()))
        dias_calendario = max(0, (hoje - d_ini).days)
    except Exception:
        dias_calendario = 0

    dias_por_semana = (sem_atual - 1) * 7
    concluidos = min(dias, max(dias_calendario, dias_por_semana))
    restantes = max(0, dias - concluidos)
    info_b = descrever_bloco(sem_atual, semanas)

    c["total_semanas"] = semanas
    c["semana_atual"] = sem_atual
    c["duracao_dias"] = dias
    c["dias_concluidos"] = concluidos
    c["dias_restantes"] = restantes
    c["progresso"] = min(1.0, concluidos / dias)
    c["expirado"] = (restantes == 0 and sem_atual >= semanas)
    c["bloco_atual"] = f"{info_b['bloco']} \u2022 {info_b['titulo']}"
    if plano.get("queixa"):
        c["queixa"] = plano["queixa"]
    return c


def avancar_semana_ciclo() -> dict:
    c = obter_ciclo_ativo()
    if not c:
        c = iniciar_ciclo(total_semanas=16, duracao_dias=112)
    nova_sem = min(c["total_semanas"], c["semana_atual"] + 1)
    c["semana_atual"] = nova_sem
    info_b = descrever_bloco(nova_sem, c["total_semanas"])
    c["bloco_atual"] = f"{info_b['bloco']} \u2022 {info_b['titulo']}"
    salvar_config("ciclo_ativo_json", json.dumps(c, ensure_ascii=False))
    salvar_config("sessao_player_json", "")
    return obter_ciclo_ativo()


def excluir_ciclo_ativo() -> None:
    salvar_config("ciclo_ativo_json", "")
    salvar_config("plano_treino_json", "")
    salvar_config("sessao_player_json", "")
