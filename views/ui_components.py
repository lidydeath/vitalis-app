import flet as ft

COR_PRIMARIA = ft.Colors.TEAL_700
COR_FUNDO = ft.Colors.GREY_50
COR_CARD = ft.Colors.WHITE


def mostrar_aviso(page: ft.Page, texto: str, erro: bool = False) -> None:
    snack = ft.SnackBar(content=ft.Text(texto, color=ft.Colors.WHITE), bgcolor=ft.Colors.RED_600 if erro else COR_PRIMARIA)
    page.overlay.append(snack)
    snack.open = True
    page.update()


def card_metrica(titulo: str, valor: str, subtitulo: str = "", cor_valor: str = COR_PRIMARIA) -> ft.Container:
    itens = [
        ft.Text(titulo, size=12, color=ft.Colors.GREY_700, weight=ft.FontWeight.W_500),
        ft.Text(valor, size=20, color=cor_valor, weight=ft.FontWeight.BOLD),
    ]
    if subtitulo:
        itens.append(ft.Text(subtitulo, size=11, color=ft.Colors.GREY_600))
    return ft.Container(
        content=ft.Column(itens, spacing=2),
        bgcolor=COR_CARD,
        padding=12,
        border_radius=12,
        border=ft.Border.all(1, ft.Colors.GREY_200),
        expand=True,
    )


def secao_titulo(texto: str) -> ft.Text:
    return ft.Text(texto, size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_900)
