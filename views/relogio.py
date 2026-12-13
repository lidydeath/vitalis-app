from pathlib import Path
import flet as ft
from integrations.samsung_health import extrair_resumo_watch, ler_arquivo_samsung
from views.ui_components import COR_CARD, COR_PRIMARIA, card_metrica, mostrar_aviso, secao_titulo


def build_view(page: ft.Page) -> ft.Column:
    resultado_col = ft.Column(spacing=8)

    def processar_bytes(nome: str, dados: bytes):
        registros, tipo = ler_arquivo_samsung(nome, dados)
        resumo = extrair_resumo_watch(registros)
        resultado_col.controls.clear()
        resultado_col.controls.append(
            ft.Text(f"{tipo}: {resumo['registros']} registros lidos.", weight=ft.FontWeight.BOLD, color=COR_PRIMARIA)
        )
        for rotulo, valor in resumo["metricas"].items():
            resultado_col.controls.append(card_metrica(rotulo, str(valor)))
        if not resumo["metricas"]:
            resultado_col.controls.append(
                ft.Text("Arquivo lido! Nenhuma coluna padrão de passos/FC/gordura detectada neste arquivo.", size=12)
            )
        page.update()

    async def escolher_arquivo(e):
        try:
            arquivos = await ft.FilePicker().pick_files(allowed_extensions=["csv", "json"])
            if arquivos and arquivos[0].path:
                caminho = Path(arquivos[0].path)
                processar_bytes(caminho.name, caminho.read_bytes())
        except Exception as err:
            mostrar_aviso(page, f"Não foi possível abrir o seletor: {err}", erro=True)

    return ft.Column([
        ft.Container(
            content=ft.Column([
                secao_titulo("Sincronizar Galaxy Watch"),
                ft.Text("1. No Samsung Health do celular, abra Configurações > Baixar dados pessoais.\n2. Selecione abaixo qualquer arquivo .csv ou .json exportado.", size=12, color=ft.Colors.GREY_700),
                ft.FilledButton("Selecionar Arquivo (.csv / .json)", icon=ft.Icons.UPLOAD_FILE, on_click=escolher_arquivo, bgcolor=COR_PRIMARIA, width=400),
            ], spacing=10),
            bgcolor=COR_CARD, padding=14, border_radius=12, border=ft.Border.all(1, ft.Colors.GREY_200),
        ),
        resultado_col,
    ], spacing=12)
