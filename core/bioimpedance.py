import math


def calcular_gordura_navy(sexo: str, altura_cm: float, pescoco_cm: float, cintura_cm: float, quadril_cm: float = 0.0) -> float:
    """Estima o % de gordura corporal pelo protocolo de circunferências US Navy."""
    if sexo.lower() == "feminino":
        soma = cintura_cm + quadril_cm - pescoco_cm
        if soma <= 0 or altura_cm <= 0:
            return 0.0
        bf = 163.205 * math.log10(soma) - 97.684 * math.log10(altura_cm) - 78.387
    else:
        diferenca = cintura_cm - pescoco_cm
        if diferenca <= 0 or altura_cm <= 0:
            return 0.0
        bf = 86.010 * math.log10(diferenca) - 70.041 * math.log10(altura_cm) + 36.76

    return round(max(3.0, min(bf, 60.0)), 1)


def classificar_rcq(rcq: float, sexo: str) -> str:
    """Classifica o risco metabólico pela Relação Cintura-Quadril (OMS)."""
    if sexo.lower() == "feminino":
        if rcq < 0.80:
            return "Baixo risco (Proporção ótima)"
        if rcq < 0.85:
            return "Risco moderado"
        return "Risco elevado"
    else:
        if rcq < 0.90:
            return "Baixo risco (Proporção ótima)"
        if rcq < 1.00:
            return "Risco moderado"
        return "Risco elevado"


def classificar_rce(rce: float) -> str:
    """Classifica o indicador cardiometabólico pela Relação Cintura-Estatura."""
    if rce < 0.50:
        return "Ideal (< 0,50)"
    if rce < 0.60:
        return "Atenção (0,50 a 0,59)"
    return "Elevado (≥ 0,60)"


def classificar_ffmi(ffmi_ajustado: float, sexo: str) -> str:
    """Classifica o desenvolvimento muscular pelo Índice de Massa Livre de Gordura."""
    if sexo.lower() == "feminino":
        if ffmi_ajustado < 14.0:
            return "Abaixo da média"
        if ffmi_ajustado < 17.0:
            return "Saudável / Tônico"
        if ffmi_ajustado < 19.0:
            return "Atlético / Hipertrofia sólida"
        return "Avançado"
    else:
        if ffmi_ajustado < 18.0:
            return "Abaixo da média"
        if ffmi_ajustado < 20.0:
            return "Saudável / Médio"
        if ffmi_ajustado < 22.0:
            return "Atlético"
        return "Avançado"


def analisar_composicao_corporal(
    peso_kg: float,
    altura_cm: float,
    pescoco_cm: float,
    cintura_cm: float,
    quadril_cm: float,
    sexo: str = "feminino",
    bf_manual: float | None = None,
) -> dict:
    """Retorna um dicionário completo com todos os índices de bioimpedância e saúde."""
    altura_m = altura_cm / 100.0
    bf_percent = bf_manual if bf_manual is not None else calcular_gordura_navy(
        sexo, altura_cm, pescoco_cm, cintura_cm, quadril_cm
    )

    massa_gorda_kg = round(peso_kg * (bf_percent / 100.0), 2)
    massa_magra_kg = round(peso_kg - massa_gorda_kg, 2)

    imc = round(peso_kg / (altura_m ** 2), 1)
    rcq = round(cintura_cm / quadril_cm, 2) if quadril_cm > 0 else 0.0
    rce = round(cintura_cm / altura_cm, 2) if altura_cm > 0 else 0.0

    ffmi = massa_magra_kg / (altura_m ** 2)
    ffmi_ajustado = round(ffmi + 6.1 * (1.80 - altura_m), 1)

    return {
        "peso_kg": round(peso_kg, 2),
        "bf_percent": round(bf_percent, 1),
        "massa_magra_kg": massa_magra_kg,
        "massa_gorda_kg": massa_gorda_kg,
        "imc": imc,
        "rcq": rcq,
        "rcq_status": classificar_rcq(rcq, sexo),
        "rce": rce,
        "rce_status": classificar_rce(rce),
        "ffmi": ffmi_ajustado,
        "ffmi_status": classificar_ffmi(ffmi_ajustado, sexo),
    }