import flet as ft
from core.nutrition import calcular_plano_nutricional
from core.workouts import resumir_sessao_treino
from database.crud import listar_corridas, listar_medidas, listar_treino, obter_perfil
from views.ui_components import COR_CARD, COR_PRIMARIA, card_metrica, secao_titulo


def build_view(page: ft.Page) -> ft.Column:
    perfil = obter_perfil()
    medidas = listar_medidas()
    treino = listar_treino()
    corridas = listar_corridas()
    ultima = medidas[-1] if medidas else None
    peso = float(ultima["peso_kg"]) if ultima else 52.8
    mm = float(ultima["massa_magra_kg"]) if ultima else None

    plano = calcular_plano_nutricional(
        peso, float(perfil.get("altura_cm", 160.0)), int(perfil.get("idade", 34)),
        perfil.get("sexo", "Feminino"), perfil.get("nivel_atividade", "Moderado (3 a 5 dias/semana)"),
        perfil.get("objetivo", "Recomposição Corporal"), mm,
    )
    resumo_treino = resumir_sessao_treino(treino) if treino else {"tonelagem_total_kg": 0}

    l1 = ft.Row([
        card_metrica("Peso Atual", f"{peso:.1f} kg" if ultima else "Sem registro", f"Data: {ultima['data']}" if ultima else "Registre em Medidas"),
        card_metrica("% de Gordura", f"{ultima['bf_percent']:.1f}%" if ultima else "—", f"Massa magra: {ultima['massa_magra_kg']:.1f} kg" if ultima else "Aguardando avaliação"),
    ], spacing=10)
    l2 = ft.Row([
        card_metrica("Meta Diária", f"{plano['meta_calorica']} kcal", f"Proteína: {plano['proteina_g']} g | Água: {plano['agua_litros']} L"),
        card_metrica("Volume de Treino", f"{resumo_treino['tonelagem_total_kg']:,.0f} kg", f"{len(corridas)} corridas registradas"),
    ], spacing=10)

    blocos = [secao_titulo("Resumo Executivo"), l1, l2]
    if ultima:
        prop = min(max(float(ultima["massa_magra_kg"]) / max(float(ultima["peso_kg"]), 1.0), 0.0), 1.0)
        blocos.append(secao_titulo("Proporção Corporal Atual"))
        blocos.append(ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Text(f"Massa Magra: {ultima['massa_magra_kg']:.1f} kg", size=12, weight=ft.FontWeight.BOLD, color=COR_PRIMARIA),
                    ft.Text(f"Gordura: {ultima['massa_gorda_kg']:.1f} kg", size=12, color=ft.Colors.PINK_600),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.ProgressBar(value=prop, color=COR_PRIMARIA, bgcolor=ft.Colors.PINK_100, height=10),
                ft.Text(f"FFMI: {ultima['ffmi']:.1f}  |  RCQ: {ultima['rcq']:.2f}  |  RCE: {ultima['rce']:.2f}", size=12, color=ft.Colors.GREY_700),
            ], spacing=8),
            bgcolor=COR_CARD, padding=14, border_radius=12, border=ft.Border.all(1, ft.Colors.GREY_200),
        ))
    else:
        blocos.append(ft.Container(
            content=ft.Text("Use a barra inferior para registrar medidas, montar sua ficha ou importar dados do Watch.", size=13, color=ft.Colors.TEAL_900),
            bgcolor=ft.Colors.TEAL_50, padding=14, border_radius=12,
        ))
    return ft.Column(blocos, spacing=12)
