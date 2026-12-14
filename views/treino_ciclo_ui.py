import flet as ft
from core.settings_manager import obter_config
from core.workout_cycles import FASES_TREINO
from views.ui_components import COR_PRIMARIA


def build_tabela_semanal(cronograma: list) -> ft.Container:
    from core.settings_manager import obter_config
    escuro = obter_config("tema", "dark") == "dark"
    cor_bg = "#1E222A" if escuro else ft.Colors.WHITE
    cor_borda = "#323846" if escuro else ft.Colors.GREY_300
    cor_texto = "#F8FAFC" if escuro else ft.Colors.GREY_900
    cor_sub = "#E2E8F0" if escuro else ft.Colors.GREY_800

    cabecalho = ft.Container(
        content=ft.Row([
            ft.Text("Dia", width=78, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE, size=12),
            ft.Text("Treino & Foco Semanal", expand=True, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE, size=12),
        ]),
        bgcolor="#E85D3F",
        padding=10,
        border_radius=8,
    )
    itens = [cabecalho]
    for idx, item in enumerate(cronograma or []):
        if isinstance(item, dict):
            dia, foco, treino = item.get("dia", ""), item.get("foco", ""), item.get("treino", "")
        else:
            dia = item[0] if len(item) > 0 else ""
            foco = item[1] if len(item) > 1 else ""
            treino = item[2] if len(item) > 2 else ""
        if idx > 0:
            itens.append(ft.Divider(height=1, color=cor_borda))
        itens.append(
            ft.Container(
                content=ft.Row(
                    [
                        ft.Text(str(dia), width=78, weight=ft.FontWeight.BOLD, color=cor_texto, size=12),
                        ft.Column(
                            [
                                ft.Text(str(foco), weight=ft.FontWeight.BOLD, color="#4ADE80", size=12),
                                ft.Text(str(treino), color=cor_sub, size=11),
                            ],
                            spacing=3,
                            expand=True,
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
                padding=10,
            )
        )
    return ft.Container(
        content=ft.Column(itens, spacing=0),
        bgcolor=cor_bg,
        border_radius=10,
        border=ft.Border.all(1, cor_borda),
    )


def build_card_ciclo(ciclo: dict | None, on_avancar_fase) -> ft.Control:
    if not ciclo:
        return ft.Container(visible=False)

    escuro = obter_config("tema", "dark") == "dark"
    expirado = ciclo["expirado"]
    dias = ciclo["dias_restantes"]
    titulo = (
        "NOTIFICAÇÃO: Seu treino expirou! Avance para o próximo nível."
        if expirado
        else f"Ciclo Ativo • Faltam {dias} dia(s) para expirar (até {ciclo['data_fim']})"
    )
    if expirado:
        cor_borda = ft.Colors.RED_400
        cor_fundo = "#361B1E" if escuro else ft.Colors.RED_50
        cor_texto = ft.Colors.RED_200 if escuro else ft.Colors.RED_900
    else:
        cor_borda = ft.Colors.AMBER_400
        cor_fundo = "#332815" if escuro else ft.Colors.AMBER_50
        cor_texto = ft.Colors.AMBER_200 if escuro else ft.Colors.AMBER_900

    dd_prox = ft.Dropdown(
        label="Selecionar Próximo Treino (Mais Avançado)",
        value=ciclo["proxima_fase"],
        options=[ft.dropdown.Option(k) for k in FASES_TREINO],
        dense=True,
    )

    return ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.NOTIFICATION_IMPORTANT_ROUNDED if expirado else ft.Icons.SCHEDULE_ROUNDED, color=cor_texto, size=20),
                        ft.Text(titulo, weight=ft.FontWeight.BOLD, size=12, color=cor_texto, expand=True),
                    ],
                    spacing=6,
                ),
                ft.Text(f"Atual: {ciclo['fase']} • Queixa: {ciclo['queixa']}", size=11, color=ft.Colors.GREY_200 if escuro else ft.Colors.GREY_800),
                dd_prox,
                ft.FilledButton(
                    "Gerar Próxima Fase Avançada",
                    icon=ft.Icons.TRENDING_UP_ROUNDED,
                    on_click=lambda e: on_avancar_fase(dd_prox.value),
                    bgcolor=ft.Colors.RED_700 if expirado else COR_PRIMARIA,
                    color=ft.Colors.WHITE,
                    width=400,
                ),
            ],
            spacing=8,
        ),
        bgcolor=cor_fundo,
        padding=12,
        border_radius=12,
        border=ft.Border.all(1.5, cor_borda),
    )
