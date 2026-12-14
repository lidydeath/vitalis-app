import flet as ft
from core.dashboard_manager import (
    adicionar_agua,
    alternar_creatina,
    alternar_treino_hoje,
    obter_resumo_painel,
)
from core.settings_manager import obter_config
from views.ui_components import mostrar_aviso

COR_VERDE = "#4ADE80"
COR_DESTAQUE = "#E85D3F"


def _paleta(escuro: bool) -> dict:
    if escuro:
        return {
            "card": "#1E222A",
            "subcard": "#262B35",
            "borda": "#323846",
            "texto": "#F8FAFC",
            "subtexto": "#CBD5E1",
        }
    return {
        "card": ft.Colors.WHITE,
        "subcard": ft.Colors.GREY_100,
        "borda": ft.Colors.GREY_300,
        "texto": ft.Colors.GREY_900,
        "subtexto": ft.Colors.GREY_700,
    }


def build_view(page: ft.Page, on_refresh=None) -> ft.Column:
    escuro = obter_config("tema", "dark") == "dark"
    pal = _paleta(escuro)
    dados = obter_resumo_painel()

    def atualizar():
        if on_refresh:
            on_refresh()
        else:
            page.update()

    def card(conteudo: ft.Control, borda: str = None) -> ft.Container:
        return ft.Container(
            content=conteudo,
            bgcolor=pal["card"],
            padding=14,
            border_radius=12,
            border=ft.Border.all(1.2 if borda else 1, borda or pal["borda"]),
        )

    # 1. Card Principal: Progresso do Ciclo Ativo
    if dados["tem_ciclo"]:
        status_txt = (
            "Ciclo expirado! Gere o próximo nível na aba Treinos."
            if dados["expirado"]
            else f"{dados['concluidos']} de {dados['total_dias']} dias concluídos • Faltam {dados['restantes']} dias"
        )
        sub_ciclo = f"Encerramento previsto: {dados['data_fim']}"
    else:
        status_txt = "Nenhum ciclo ativo no momento"
        sub_ciclo = "Vá na aba Treinos > Treino Automático para gerar seu ciclo."

    card_ciclo = card(
        ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.BOLT_ROUNDED, color=COR_VERDE, size=20),
                        ft.Text("PROGRESO DO CICLO DE TREINO".replace("PROGRESO", "PROGRESSO"), size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True),
                        ft.Container(
                            content=ft.Text(dados["fase"].split(" • ")[0], size=11, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                            bgcolor=pal["subcard"],
                            padding=6,
                            border_radius=8,
                        ),
                    ],
                    spacing=6,
                ),
                ft.Text(status_txt, size=14, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                ft.ProgressBar(
                    value=dados["progresso"],
                    color=COR_DESTAQUE if dados["expirado"] else COR_VERDE,
                    bgcolor=pal["subcard"],
                    height=8,
                    border_radius=6,
                ),
                ft.Text(sub_ciclo, size=11, color=pal["subtexto"]),
            ],
            spacing=8,
        ),
        borda=COR_DESTAQUE if dados["expirado"] else None,
    )

    # 2. Consistencia Semanal (7 dias)
    bolinhas = []
    for item in dados["semana"]:
        ativo = item["feito"]
        bolinhas.append(
            ft.Column(
                [
                    ft.Container(
                        content=ft.Icon(
                            ft.Icons.CHECK_ROUNDED if ativo else ft.Icons.CIRCLE_OUTLINED,
                            size=16,
                            color="#0F172A" if ativo else pal["subtexto"],
                        ),
                        width=34,
                        height=34,
                        border_radius=17,
                        bgcolor=COR_VERDE if ativo else pal["subcard"],
                        border=ft.Border.all(1.5, COR_VERDE if item["hoje"] else pal["borda"]),
                        alignment=ft.Alignment(0, 0),
                    ),
                    ft.Text(
                        item["dia"],
                        size=11,
                        weight=ft.FontWeight.BOLD if item["hoje"] else FontWeight.NORMAL if False else ft.FontWeight.W_500,
                        color=COR_VERDE if item["hoje"] else pal["subtexto"],
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
            )
        )

    card_semana = card(
        ft.Column(
            [
                ft.Row(
                    [
                        ft.Text("CONSISTÊNCIA SEMANAL", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True),
                        ft.Text(f"{dados['dias_feitos_semana']}/7 dias", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                    ]
                ),
                ft.Row(bolinhas, alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ],
            spacing=10,
        )
    )

    # 3. Treino de Hoje + Botao Check-in
    def concluir_hoje(e):
        feito = alternar_treino_hoje()
        mostrar_aviso(page, "Treino de hoje concluído! Mais um dia na conta." if feito else "Check-in do dia desmarcado.")
        atualizar()

    card_hoje = card(
        ft.Column(
            [
                ft.Text("TREINO DE HOJE", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE),
                ft.Text(dados["treino_hoje"], size=14, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                ft.FilledButton(
                    "Treino Concluído Hoje ✓" if dados["treinou_hoje"] else "Marcar Treino de Hoje como Concluído",
                    icon=ft.Icons.CHECK_CIRCLE_ROUNDED if dados["treinou_hoje"] else ft.Icons.PLAY_ARROW_ROUNDED,
                    bgcolor="#166534" if dados["treinou_hoje"] else COR_DESTAQUE,
                    color=ft.Colors.WHITE,
                    on_click=concluir_hoje,
                    width=500,
                ),
            ],
            spacing=8,
        )
    )

    # 4. Composicao Corporal & Meta
    card_corpo = card(
        ft.Column(
            [
                ft.Text("TELEMETRIA CORPORAL & META", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE),
                ft.Row(
                    [
                        ft.Container(
                            content=ft.Column([
                                ft.Text("Peso Atual", size=11, color=pal["subtexto"]),
                                ft.Text(dados["peso_atual"], size=15, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                                ft.Text("Meta: 56 kg", size=11, color=COR_VERDE),
                            ], spacing=2),
                            bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True,
                        ),
                        ft.Container(
                            content=ft.Column([
                                ft.Text("Gordura / RCQ", size=11, color=pal["subtexto"]),
                                ft.Text(f"{dados['bf_atual']} • {dados['rcq_atual']}", size=15, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                                ft.Text("Meta BF: 22%", size=11, color=COR_VERDE),
                            ], spacing=2),
                            bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True,
                        ),
                    ],
                    spacing=8,
                ),
            ],
            spacing=8,
        )
    )

    # 5. Hidratacao & Creatina (1 toque)
    prog_agua = min(1.0, dados["agua_ml"] / max(1, dados["meta_agua"]))

    def beber_agua(e):
        novo = adicionar_agua(250)
        mostrar_aviso(page, f"+250 ml registrados! Total hoje: {novo} ml")
        atualizar()

    def marcar_creatina(e):
        ok = alternar_creatina()
        mostrar_aviso(page, "Creatina diária registrada!" if ok else "Registro de creatina desmarcado.")
        atualizar()

    card_habitos = card(
        ft.Column(
            [
                ft.Row(
                    [
                        ft.Text("HIDRATAÇÃO & SUPLEMENTAÇÃO", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True),
                        ft.Text(f"{dados['agua_ml']} / {dados['meta_agua']} ml", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                    ]
                ),
                ft.ProgressBar(value=prog_agua, color="#38BDF8", bgcolor=pal["subcard"], height=7, border_radius=6),
                ft.Row(
                    [
                        ft.OutlinedButton("+250 ml Água", icon=ft.Icons.WATER_DROP_OUTLINED, on_click=beber_agua, expand=True),
                        ft.FilledButton(
                            "Creatina ✓" if dados["creatina"] else "Creatina",
                            icon=ft.Icons.CHECK_ROUNDED if dados["creatina"] else ft.Icons.SCIENCE_OUTLINED,
                            bgcolor="#166534" if dados["creatina"] else pal["subcard"],
                            color=ft.Colors.WHITE if dados["creatina"] else pal["texto"],
                            on_click=marcar_creatina,
                            expand=True,
                        ),
                    ],
                    spacing=8,
                ),
            ],
            spacing=8,
        )
    )

    return ft.Column([card_ciclo, card_semana, card_hoje, card_corpo, card_habitos], spacing=10)
