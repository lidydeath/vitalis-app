import flet as ft
from core.settings_manager import obter_config
from views import treino_manual, treino_sugestao


def build_view(page: ft.Page, on_refresh=None) -> ft.Column:
    escuro = obter_config("tema", "dark") == "dark"
    cor_verde = "#16A34A"
    cor_borda_verde = "#4ADE80"
    cor_inativo_bg = "#262B35" if escuro else "#E2E8F0"
    cor_inativo_txt = "#CBD5E1" if escuro else "#1E293B"
    cor_borda_inativa = "#323846" if escuro else "#CBD5E1"

    conteudo_aba = ft.Container()

    btn_inteligente = ft.FilledButton(
        "Treino Inteligente",
        icon=ft.Icons.AUTO_AWESOME_ROUNDED,
        expand=True,
    )
    btn_manual = ft.FilledButton(
        "Treino Manual",
        icon=ft.Icons.EDIT_NOTE_ROUNDED,
        expand=True,
    )

    def _aplicar_estilo(ativo: str):
        for btn, sel in ((btn_inteligente, ativo == "inteligente"), (btn_manual, ativo == "manual")):
            bg = cor_verde if sel else cor_inativo_bg
            fg = ft.Colors.WHITE if sel else cor_inativo_txt
            bd = cor_borda_verde if sel else cor_borda_inativa
            btn.bgcolor = bg
            btn.color = fg
            btn.style = ft.ButtonStyle(
                bgcolor=bg,
                color=fg,
                side=ft.BorderSide(1.5 if sel else 1, bd),
            )

    def _carregar_conteudo(ativo: str):
        if ativo == "inteligente":
            if hasattr(treino_sugestao, "build_sugestao_panel"):
                conteudo_aba.content = treino_sugestao.build_sugestao_panel(page, on_refresh)
            else:
                conteudo_aba.content = treino_sugestao.build_view(page, on_refresh)
        else:
            if hasattr(treino_manual, "build_manual_panel"):
                conteudo_aba.content = treino_manual.build_manual_panel(page, on_refresh)
            else:
                conteudo_aba.content = treino_manual.build_view(page, on_refresh)

    def selecionar_inteligente(e=None):
        _aplicar_estilo("inteligente")
        _carregar_conteudo("inteligente")
        page.update()

    def selecionar_manual(e=None):
        _aplicar_estilo("manual")
        _carregar_conteudo("manual")
        page.update()

    btn_inteligente.on_click = selecionar_inteligente
    btn_manual.on_click = selecionar_manual

    _aplicar_estilo("inteligente")
    _carregar_conteudo("inteligente")

    barra_botoes = ft.Row([btn_inteligente, btn_manual], spacing=8)
    return ft.Column([barra_botoes, conteudo_aba], spacing=12)
