import flet as ft
from database.models import init_db
from views import dieta, medidas, painel, relogio, treinos
from views.ui_components import COR_FUNDO, COR_PRIMARIA


def main(page: ft.Page) -> None:
    init_db()
    page.title = "Vitalis"
    page.bgcolor = COR_FUNDO
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0

    try:
        page.window.width = 412
        page.window.height = 840
    except Exception:
        pass

    aba_atual = {"indice": 0}
    area_conteudo = ft.Container(padding=16, expand=True)

    def renderizar_aba():
        idx = aba_atual["indice"]
        if idx == 0:
            area_conteudo.content = painel.build_view(page)
        elif idx == 1:
            area_conteudo.content = medidas.build_view(page, renderizar_aba)
        elif idx == 2:
            area_conteudo.content = treinos.build_view(page, renderizar_aba)
        elif idx == 3:
            area_conteudo.content = dieta.build_view(page, renderizar_aba)
        elif idx == 4:
            area_conteudo.content = relogio.build_view(page)
        page.update()

    def mudar_aba(e):
        aba_atual["indice"] = e.control.selected_index
        renderizar_aba()

    page.appbar = ft.AppBar(
        title=ft.Text("Vitalis • Saúde & Performance", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD, size=18),
        bgcolor=COR_PRIMARIA,
    )

    page.navigation_bar = ft.NavigationBar(
        selected_index=0,
        on_change=mudar_aba,
        bgcolor=ft.Colors.WHITE,
        indicator_color=ft.Colors.TEAL_100,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.DASHBOARD_ROUNDED, label="Painel"),
            ft.NavigationBarDestination(icon=ft.Icons.STRAIGHTEN_ROUNDED, label="Medidas"),
            ft.NavigationBarDestination(icon=ft.Icons.FITNESS_CENTER_ROUNDED, label="Treinos"),
            ft.NavigationBarDestination(icon=ft.Icons.RESTAURANT_ROUNDED, label="Dieta"),
            ft.NavigationBarDestination(icon=ft.Icons.WATCH_ROUNDED, label="Watch"),
        ],
    )

    page.add(ft.Column([area_conteudo], scroll=ft.ScrollMode.AUTO, expand=True))
    renderizar_aba()


if __name__ == "__main__":
    if hasattr(ft, "run"):
        ft.run(main)
    else:
        ft.app(main)
