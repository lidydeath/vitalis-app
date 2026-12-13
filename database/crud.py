from database.models import get_connection


def obter_perfil() -> dict:
    """Retorna os dados do perfil atual."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM perfil WHERE id = 1").fetchone()
    conn.close()
    return dict(row) if row else {}


def salvar_perfil(sexo: str, idade: int, altura_cm: float, nivel_atividade: str, objetivo: str) -> None:
    """Atualiza o perfil do usuário."""
    conn = get_connection()
    conn.execute(
        """
        UPDATE perfil
        SET sexo = ?, idade = ?, altura_cm = ?, nivel_atividade = ?, objetivo = ?
        WHERE id = 1
        """,
        (sexo, int(idade), float(altura_cm), nivel_atividade, objetivo),
    )
    conn.commit()
    conn.close()


def salvar_medida(dados: dict) -> None:
    """Insere um novo registro de medidas e bioimpedância."""
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO medidas (
            data, peso_kg, pescoco_cm, cintura_cm, quadril_cm,
            bf_percent, massa_magra_kg, massa_gorda_kg, rcq, rce, ffmi, observacoes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            dados["data"],
            float(dados["peso_kg"]),
            float(dados["pescoco_cm"]),
            float(dados["cintura_cm"]),
            float(dados["quadril_cm"]),
            float(dados["bf_percent"]),
            float(dados["massa_magra_kg"]),
            float(dados["massa_gorda_kg"]),
            float(dados["rcq"]),
            float(dados["rce"]),
            float(dados["ffmi"]),
            dados.get("observacoes", ""),
        ),
    )
    conn.commit()
    conn.close()


def listar_medidas() -> list[dict]:
    """Retorna o histórico de medidas ordenado por data."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM medidas ORDER BY data ASC, id ASC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def listar_treino() -> list[dict]:
    """Retorna os exercícios da ficha de treino atual."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, dia_treino, grupo_muscular, exercicio, series, repeticoes, carga_kg, observacoes "
        "FROM ficha_treino ORDER BY dia_treino, id"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def adicionar_exercicio(item: dict) -> None:
    """Adiciona um exercício à ficha de treino."""
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO ficha_treino (dia_treino, grupo_muscular, exercicio, series, repeticoes, carga_kg, observacoes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            str(item.get("dia_treino") or "Treino A"),
            str(item.get("grupo_muscular") or "Geral"),
            str(item.get("exercicio") or "").strip(),
            int(item.get("series") or 3),
            int(item.get("repeticoes") or 12),
            float(item.get("carga_kg") or 0.0),
            str(item.get("observacoes") or ""),
        ),
    )
    conn.commit()
    conn.close()


def remover_exercicio(exercicio_id: int) -> None:
    """Remove um exercício pelo ID."""
    conn = get_connection()
    conn.execute("DELETE FROM ficha_treino WHERE id = ?", (int(exercicio_id),))
    conn.commit()
    conn.close()


def salvar_corrida(dados: dict) -> None:
    """Salva uma sessão de corrida."""
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO corridas (data, distancia_km, tempo_min, pace_formatado, velocidade_kmh, fc_media, calorias)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            dados["data"],
            float(dados["distancia_km"]),
            float(dados["tempo_min"]),
            dados["pace_formatado"],
            float(dados["velocidade_kmh"]),
            int(dados["fc_media"]) if dados.get("fc_media") else None,
            int(dados["calorias"]) if dados.get("calorias") else None,
        ),
    )
    conn.commit()
    conn.close()


def listar_corridas() -> list[dict]:
    """Retorna o histórico de corridas."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM corridas ORDER BY data DESC, id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]
