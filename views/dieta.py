import flet as ft
from core.nutrition import FATORES_ATIVIDADE, calcular_plano_nutricional
from database.crud import listar_medidas, obter_perfil, salvar_perfil
from views.ui_components import COR_CARD, COR_PRIMARIA, card_metrica, mostrar_aviso, secao_titulo

OBJETIVOS = ["Recomposição Corporal", "Hipertrofia / Ganho Limpo", "Definição / Emagrecimento", "Manutenção"]


def build_view(page: ft.Page, on_refresh) -> ft.Column:
    perfil = obter_perfil()
    medidas = listar_medidas()
    ultima = medidas[-1] if medidas else None
    peso_base = float(ultima["peso_kg"]) if ultima else 52.8
    mm_base = float(ultima["massa_magra_kg"]) if ultima else None

    dd_sexo = ft.Dropdown(label="Sexo", value=perfil.get("sexo", "Feminino"), options=[ft.dropdown.Option("Feminino"), ft.dropdown.Option("Masculino")], dense=True, expand=True)
    c_idade = ft.TextField(label="Idade", value=str(perfil.get("idade", 34)), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    c_altura = ft.TextField(label="Altura (cm)", value=str(perfil.get("altura_cm", 160.0)), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    dd_ativ = ft.Dropdown(label="Atividade", value=perfil.get("nivel_atividade", "Moderado (3 a 5 dias/semana)"), options=[ft.dropdown.Option(k) for k in FATORES_ATIVIDADE.keys()], dense=True)
    dd_obj = ft.Dropdown(label="Objetivo", value=perfil.get("objetivo", "Recomposição Corporal"), options=[ft.dropdown.Option(o) for o in OBJETIVOS], dense=True)

    def salvar_clique(e):
        try:
            salvar_perfil(dd_sexo.value, int(c_idade.value), float(c_altura.value.replace(",", ".")), dd_ativ.value, dd_obj.value)
            mostrar_aviso(page, "Metas nutricionais recalculadas!")
            on_refresh()
        except Exception as err:
            mostrar_aviso(page, f"Erro ao salvar perfil: {err}", erro=True)
    plano = calcular_plano_nutricional(
        peso_base, float(perfil.get("altura_cm", 160.0)), int(perfil.get("idade", 34)),
        perfil.get("sexo", "Feminino"), perfil.get("nivel_atividade", "Moderado (3 a 5 dias/semana)"),
        perfil.get("objetivo", "Recomposição Corporal"), mm_base,
    )

    refeicoes = [("Café da Manhã (25%)", 0.25), ("Almoço (35%)", 0.35), ("Lanche / Pré-Treino (15%)", 0.15), ("Jantar (25%)", 0.25)]
    cards_ref = [
        ft.Container(
            content=ft.Column([
                ft.Row([ft.Text(nome, weight=ft.FontWeight.BOLD, size=13), ft.Text(f"{round(plano['meta_calorica'] * pct)} kcal", color=COR_PRIMARIA, weight=ft.FontWeight.BOLD, size=13)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Text(f"P: {round(plano['proteina_g'] * pct)}g  •  C: {round(plano['carboidrato_g'] * pct)}g  •  G: {round(plano['gordura_g'] * pct)}g", size=12, color=ft.Colors.GREY_700),
            ], spacing=3),
            bgcolor=COR_CARD, padding=10, border_radius=10, border=ft.Border.all(1, ft.Colors.GREY_200),
        ) for nome, pct in refeicoes
    ]

    return ft.Column([
        ft.Text(f"Base: {peso_base:.1f} kg | {plano['metodo_tmb']}", size=12, color=ft.Colors.GREY_700),
        ft.Row([card_metrica("Meta Calórica", f"{plano['meta_calorica']} kcal", f"TMB: {plano['tmb_kcal']} | GET: {plano['get_kcal']}"), card_metrica("Hidratação", f"{plano['agua_litros']:.2f} L", "35 ml por kg/dia")], spacing=8),
        ft.Row([card_metrica("Proteínas", f"{plano['proteina_g']} g", f"{plano['proteina_g'] * 4} kcal"), card_metrica("Carboidratos", f"{plano['carboidrato_g']} g", f"{plano['carboidrato_g'] * 4} kcal"), card_metrica("Gorduras", f"{plano['gordura_g']} g", f"{plano['gordura_g'] * 9} kcal")], spacing=6),
        secao_titulo("Divisão Sugerida (4 Refeições)"),
        *cards_ref,
        ft.Container(content=ft.Column([secao_titulo("Ajustar Perfil Metabólico"), ft.Row([dd_sexo, c_idade, c_altura], spacing=8), dd_ativ, dd_obj, ft.FilledButton("Recalcular Dieta", on_click=salvar_clique, bgcolor=COR_PRIMARIA, width=400)], spacing=8), bgcolor=COR_CARD, padding=12, border_radius=12, border=ft.Border.all(1, ft.Colors.GREY_200)),
    ], spacing=12)
