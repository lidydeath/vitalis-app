from datetime import date
import flet as ft
from core.workouts import calcular_pace_corrida, resumir_sessao_treino
from database.crud import adicionar_exercicio, listar_corridas, listar_treino, remover_exercicio, salvar_corrida
from views.ui_components import COR_CARD, COR_PRIMARIA, card_metrica, mostrar_aviso, secao_titulo


def build_view(page: ft.Page, on_refresh) -> ft.Column:
    exercicios = listar_treino()
    corridas = listar_corridas()
    resumo = resumir_sessao_treino(exercicios)

    c_dia = ft.TextField(label="Dia", value="Treino A", dense=True, expand=True)
    c_grupo = ft.TextField(label="Grupo", value="Glúteos", dense=True, expand=True)
    c_ex = ft.TextField(label="Exercício", hint_text="Ex: Elevação Pélvica", dense=True)
    c_ser = ft.TextField(label="Séries", value="4", keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    c_rep = ft.TextField(label="Reps", value="10", keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    c_carga = ft.TextField(label="Carga (kg)", value="30", keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)

    def add_ex(e):
        if not c_ex.value.strip():
            mostrar_aviso(page, "Digite o nome do exercício.", erro=True)
            return
        try:
            adicionar_exercicio({
                "dia_treino": c_dia.value.strip(),
                "grupo_muscular": c_grupo.value.strip(),
                "exercicio": c_ex.value.strip(),
                "series": int(c_ser.value),
                "repeticoes": int(c_rep.value),
                "carga_kg": float(c_carga.value.replace(",", ".")),
            })
            mostrar_aviso(page, "Exercício adicionado!")
            on_refresh()
        except Exception as err:
            mostrar_aviso(page, f"Erro: {err}", erro=True)

    def del_ex(ex_id: int):
        remover_exercicio(ex_id)
        mostrar_aviso(page, "Exercício removido.")
        on_refresh()
    cards_ex = [
        ft.Container(
            content=ft.Row([
                ft.Column([
                    ft.Text(f"{it['dia_treino']} • {it['grupo_muscular']}", size=11, color=COR_PRIMARIA, weight=ft.FontWeight.BOLD),
                    ft.Text(it["exercicio"], size=14, weight=ft.FontWeight.BOLD),
                    ft.Text(f"{it['series']}x{it['repeticoes']} com {it['carga_kg']} kg", size=12, color=ft.Colors.GREY_700),
                ], spacing=2, expand=True),
                ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_color=ft.Colors.RED_400, on_click=lambda e, i=it["id"]: del_ex(i)),
            ]),
            bgcolor=COR_CARD, padding=10, border_radius=10, border=ft.Border.all(1, ft.Colors.GREY_200),
        ) for it in exercicios
    ]

    c_dist = ft.TextField(label="Distância (km)", value="3.0", keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    c_tempo = ft.TextField(label="Tempo (min)", value="20", keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)

    def add_corrida(e):
        try:
            dist, tempo = float(c_dist.value.replace(",", ".")), float(c_tempo.value.replace(",", "."))
            pace = calcular_pace_corrida(dist, tempo)
            salvar_corrida({"data": str(date.today()), "distancia_km": dist, "tempo_min": tempo, "pace_formatado": pace["pace_formatado"], "velocidade_kmh": pace["velocidade_kmh"]})
            mostrar_aviso(page, f"Corrida salva! Ritmo: {pace['pace_formatado']}")
            on_refresh()
        except Exception as err:
            mostrar_aviso(page, f"Erro na corrida: {err}", erro=True)

    cards_cor = [
        ft.Container(
            content=ft.Row([ft.Text(f"{c['data']} • {c['distancia_km']} km", weight=ft.FontWeight.BOLD, size=13), ft.Text(f"{c['pace_formatado']} ({c['velocidade_kmh']} km/h)", size=12, color=COR_PRIMARIA)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            bgcolor=COR_CARD, padding=10, border_radius=8, border=ft.Border.all(1, ft.Colors.GREY_200),
        ) for c in corridas[:5]
    ]

    return ft.Column([
        ft.Row([card_metrica("Tonelagem Total", f"{resumo['tonelagem_total_kg']:,.0f} kg"), card_metrica("Séries na Ficha", f"{resumo['series_totais']} séries")], spacing=8),
        ft.Container(content=ft.Column([secao_titulo("Adicionar Exercício"), ft.Row([c_dia, c_grupo], spacing=8), c_ex, ft.Row([c_ser, c_rep, c_carga], spacing=8), ft.FilledButton("Adicionar à Ficha", on_click=add_ex, bgcolor=COR_PRIMARIA, width=400)], spacing=8), bgcolor=COR_CARD, padding=12, border_radius=12, border=ft.Border.all(1, ft.Colors.GREY_200)),
        secao_titulo("Minha Ficha Atual"),
        *(cards_ex or [ft.Text("Nenhum exercício cadastrado ainda.", size=12, color=ft.Colors.GREY_600)]),
        ft.Container(content=ft.Column([secao_titulo("Registrar Corrida"), ft.Row([c_dist, c_tempo], spacing=8), ft.FilledButton("Salvar Corrida", on_click=add_corrida, bgcolor=COR_PRIMARIA, width=400)], spacing=8), bgcolor=COR_CARD, padding=12, border_radius=12, border=ft.Border.all(1, ft.Colors.GREY_200)),
        *cards_cor,
    ], spacing=12)
