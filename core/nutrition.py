FATORES_ATIVIDADE = {
    "Sedentário (pouco ou nenhum exercício)": 1.2,
    "Leve (1 a 3 dias/semana)": 1.375,
    "Moderado (3 a 5 dias/semana)": 1.55,
    "Intenso (6 a 7 dias/semana)": 1.725,
    "Muito Intenso (treino pesado + corrida/cardio)": 1.9,
}


def calcular_tmb(
    peso_kg: float,
    altura_cm: float,
    idade: int,
    sexo: str = "feminino",
    massa_magra_kg: float | None = None,
) -> tuple[float, str]:
    """Calcula a Taxa Metabólica Basal usando Cunningham (se houver massa magra) ou Mifflin-St Jeor."""
    if massa_magra_kg and massa_magra_kg > 0:
        tmb = 500 + (22 * massa_magra_kg)
        return round(tmb, 0), "Cunningham (baseada na Massa Magra)"

    if sexo.lower() == "feminino":
        tmb = (10 * peso_kg) + (6.25 * altura_cm) - (5 * idade) - 161
    else:
        tmb = (10 * peso_kg) + (6.25 * altura_cm) - (5 * idade) + 5

    return round(tmb, 0), "Mifflin-St Jeor"


def calcular_plano_nutricional(
    peso_kg: float,
    altura_cm: float,
    idade: int,
    sexo: str = "feminino",
    nivel_atividade: str = "Moderado (3 a 5 dias/semana)",
    objetivo: str = "Recomposição Corporal",
    massa_magra_kg: float | None = None,
) -> dict:
    """Calcula TMB, GET, meta calórica, macronutrientes e hidratação diária."""
    tmb, metodo_tmb = calcular_tmb(peso_kg, altura_cm, idade, sexo, massa_magra_kg)
    fator = FATORES_ATIVIDADE.get(nivel_atividade, 1.55)
    get = round(tmb * fator, 0)

    ajustes_objetivo = {
        "Recomposição Corporal": (-100, 2.0, 0.9),
        "Hipertrofia / Ganho Limpo": (250, 2.0, 0.9),
        "Definição / Emagrecimento": (-350, 2.1, 0.8),
        "Manutenção": (0, 1.8, 0.9),
    }
    ajuste_kcal, prot_por_kg, gord_por_kg = ajustes_objetivo.get(objetivo, (0, 2.0, 0.9))

    meta_calorica = max(1200, round(get + ajuste_kcal, 0))
    proteina_g = round(peso_kg * prot_por_kg, 0)
    gordura_g = round(peso_kg * gord_por_kg, 0)

    kcal_prot_gord = (proteina_g * 4) + (gordura_g * 9)
    carboidrato_g = max(50, round((meta_calorica - kcal_prot_gord) / 4, 0))
    agua_ml = round(peso_kg * 35, 0)

    return {
        "tmb_kcal": int(tmb),
        "metodo_tmb": metodo_tmb,
        "get_kcal": int(get),
        "meta_calorica": int(meta_calorica),
        "proteina_g": int(proteina_g),
        "carboidrato_g": int(carboidrato_g),
        "gordura_g": int(gordura_g),
        "agua_litros": round(agua_ml / 1000, 2),
    }