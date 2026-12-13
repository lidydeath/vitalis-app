import csv
import io
import json


def ler_arquivo_samsung(nome_arquivo: str, conteudo_bytes: bytes) -> tuple[list[dict], str]:
    """Lê arquivos CSV ou JSON do Samsung Health em Python puro (compatível com Android)."""
    nome = nome_arquivo.lower()
    texto = conteudo_bytes.decode("utf-8", errors="ignore")

    if nome.endswith(".json"):
        dados = json.loads(texto)
        registros = dados if isinstance(dados, list) else [dados]
        return [r for r in registros if isinstance(r, dict)], "JSON Samsung Health"

    linhas = [ln for ln in texto.splitlines() if ln.strip()]
    if not linhas:
        return [], "CSV Vazio"

    inicio = 1 if linhas[0].startswith("com.samsung.") or (len(linhas) > 1 and linhas[1].count(",") > linhas[0].count(",")) else 0
    leitor = csv.DictReader(io.StringIO("\n".join(linhas[inicio:])))
    registros = [{k: v for k, v in row.items() if k and v not in (None, "")} for row in leitor]
    return registros, "CSV Samsung Health"


def extrair_resumo_watch(registros: list[dict]) -> dict:
    """Calcula médias das métricas numéricas encontradas no arquivo do relógio."""
    resumo = {"registros": len(registros), "metricas": {}}
    if not registros:
        return resumo

    mapa_colunas = {
        "step": "Média de Passos",
        "calorie": "Calorias Médias (kcal)",
        "heart_rate": "FC Média (bpm)",
        "duration": "Duração Média (min)",
        "body_fat": "% Gordura (Watch)",
        "skeletal_muscle": "Massa Muscular (kg)",
        "distance": "Distância Média (m)",
    }

    somas: dict[str, list[float]] = {rotulo: [] for rotulo in mapa_colunas.values()}
    for reg in registros:
        for col, val in reg.items():
            col_low = str(col).lower()
            for chave, rotulo in mapa_colunas.items():
                if chave in col_low:
                    try:
                        somas[rotulo].append(float(val))
                    except (ValueError, TypeError):
                        pass

    for rotulo, valores in somas.items():
        if valores:
            resumo["metricas"][rotulo] = round(sum(valores) / len(valores), 1)
    return resumo
