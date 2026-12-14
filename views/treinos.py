import flet as ft
from views import treino_manual, treino_sugestao
from views.ui_components import COR_PRIMARIA

MODO = {"atual": "manual"}


def build_view(page: ft.Page, on_refresh) -> ft.Column:
    def trocar_modo(novo_modo: str):
        def _handler(e):
            MODO["atual"] = novo_modo
            on_refresh()
        return _handler

    eh_manual = MODO["atual"] == "manual"
    btn_manual = ft.FilledButton(
        "Treino Manual",
        icon=ft.Icons.EDIT_NOTE_ROUNDED,
        on_click=trocar_modo("manual"),
        bgcolor="#4ADE80" if eh_manual else ft.Colors.GREY_200,
        color=ft.Colors.WHITE if eh_manual else ft.Colors.GREY_800,
        expand=True,
    )
    btn_cientifico = ft.FilledButton(
        "Treino Automático",
        icon=ft.Icons.AUTO_AWESOME,
        on_click=trocar_modo("cientifico"),
        bgcolor="#4ADE80" if not eh_manual else ft.Colors.GREY_200,
        color=ft.Colors.WHITE if not eh_manual else ft.Colors.GREY_800,
        expand=True,
    )

    conteudo = (
        treino_manual.build_view(page, on_refresh)
        if eh_manual
        else treino_sugestao.build_sugestao_panel(page, on_refresh)
    )

    return ft.Column(
        [
            ft.Row([btn_manual, btn_cientifico], spacing=8),
            conteudo,
        ],
        spacing=12,
    )
