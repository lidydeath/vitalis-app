def calcular_tonelagem_exercicio(series: int, repeticoes: int, carga_kg: float) -> float:
    """Calcula o volume total de carga (tonelagem) de um exercício."""
    return round(series * repeticoes * carga_kg, 2)


def resumir_sessao_treino(exercicios: list[dict]) -> dict:
    """Soma séries totais e tonelagem geral e por grupo muscular."""
    tonelagem_total = 0.0
    series_totais = 0
    por_grupo: dict[str, float] = {}

    for item in exercicios:
        series = int(item.get("series", 0))
        reps = int(item.get("repeticoes", 0))
        carga = float(item.get("carga_kg", 0.0))
        grupo = item.get("grupo_muscular", "Geral")

        ton = calcular_tonelagem_exercicio(series, reps, carga)
        tonelagem_total += ton
        series_totais += series
        por_grupo[grupo] = round(por_grupo.get(grupo, 0.0) + ton, 2)

    return {
        "tonelagem_total_kg": round(tonelagem_total, 2),
        "series_totais": series_totais,
        "por_grupo": por_grupo,
    }


def calcular_pace_corrida(distancia_km: float, tempo_minutos: float) -> dict:
    """Calcula o pace médio (min/km) e a velocidade média (km/h) de uma corrida."""
    if distancia_km <= 0 or tempo_minutos <= 0:
        return {"pace_formatado": "00:00", "pace_decimal": 0.0, "velocidade_kmh": 0.0}

    pace_decimal = tempo_minutos / distancia_km
    minutos = int(pace_decimal)
    segundos = int(round((pace_decimal - minutos) * 60))

    if segundos == 60:
        minutos += 1
        segundos = 0

    velocidade_kmh = distancia_km / (tempo_minutos / 60.0)

    return {
        "pace_formatado": f"{minutos:02d}:{segundos:02d} min/km",
        "pace_decimal": round(pace_decimal, 2),
        "velocidade_kmh": round(velocidade_kmh, 1),
    }