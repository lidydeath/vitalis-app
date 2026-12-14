import inspect
import flet as ft
from pathlib import Path
from database.models import init_db
from core.settings_manager import obter_config
from views import configuracoes, dieta, medidas, painel, relogio, treinos

COR_DESTAQUE = "#E85D3F"


def main(page: ft.Page):
    init_db()
    page.title = "Valkyrie APP"
    page.padding = 12
    page.theme = ft.Theme(color_scheme_seed=COR_DESTAQUE)
    page.dark_theme = ft.Theme(color_scheme_seed=COR_DESTAQUE)
    page.theme_mode = ft.ThemeMode.DARK if obter_config("tema", "dark") == "dark" else ft.ThemeMode.LIGHT

    estado = {"aba": 0}
    area_conteudo = ft.Container(expand=True)

    def renderizar_aba():
        idx = estado["aba"]
        telas = [painel.build_view, medidas.build_view, treinos.build_view, dieta.build_view, configuracoes.build_view, relogio.build_view]
        fn = telas[idx]; area_conteudo.content = fn(page, renderizar_aba) if len(inspect.signature(fn).parameters) >= 2 else fn(page)
        page.update()

    def mudar_aba(e):
        estado["aba"] = e.control.selected_index
        renderizar_aba()

    def abrir_watch(e):
        estado["aba"] = 5
        renderizar_aba()

    logo = ft.Image(src="icon.png", width=28, height=28, fit="cover") if Path("assets/icon.png").exists() else ft.Icon(ft.Icons.SHIELD_ROUNDED, color=COR_DESTAQUE)
    page.appbar = ft.AppBar(
        leading=ft.Container(content=logo, padding=8),
        title=ft.Text("Valkyrie APP", weight=ft.FontWeight.BOLD, size=18),
        actions=[ft.IconButton(ft.Icons.WATCH_ROUNDED, tooltip="Galaxy Watch", on_click=abrir_watch)],
    )
    page.navigation_bar = ft.NavigationBar(
        selected_index=0,
        on_change=mudar_aba,
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.HOME_OUTLINED, selected_icon=ft.Icons.HOME_ROUNDED, label="Painel"),
            ft.NavigationBarDestination(icon=ft.Icons.STRAIGHTEN_OUTLINED, selected_icon=ft.Icons.STRAIGHTEN_ROUNDED, label="Medidas"),
            ft.NavigationBarDestination(icon=ft.Icons.FITNESS_CENTER_OUTLINED, selected_icon=ft.Icons.FITNESS_CENTER_ROUNDED, label="Treinos"),
            ft.NavigationBarDestination(icon=ft.Icons.RESTAURANT_OUTLINED, selected_icon=ft.Icons.RESTAURANT_ROUNDED, label="Dieta"),
            ft.NavigationBarDestination(icon=ft.Icons.SETTINGS_OUTLINED, selected_icon=ft.Icons.SETTINGS_ROUNDED, label="Configurações"),
        ],
    )
    page.add(ft.Column([area_conteudo], scroll=ft.ScrollMode.AUTO, expand=True))
    renderizar_aba()


if __name__ == "__main__":
    if hasattr(ft, "run"):
        ft.run(main, assets_dir="assets")
    else:
        ft.app(main, assets_dir="assets")
