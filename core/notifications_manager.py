import subprocess
import sys
from datetime import date, datetime
import flet as ft
from core.dashboard_manager import (
    alternar_creatina,
    marcar_treino_hoje_concluido,
    obter_resumo_painel,
)
from core.settings_manager import obter_config, salvar_config
from views.ui_components import mostrar_aviso

COR_VERDE = "#4ADE80"
COR_DESTAQUE = "#E85D3F"


def disparar_notificacao_nativa(titulo: str, mensagem: str) -> None:
    # Evita spam repetindo o mesmo alerta nativo no mesmo dia
    hoje_chave = f"notif_nativa_{date.today().isoformat()}_{titulo[:12]}"
    if obter_config(hoje_chave, "") == "1":
        return
    salvar_config(hoje_chave, "1")

    if sys.platform.startswith("win"):
        try:
            t_esc = titulo.replace("'", "''")
            m_esc = mensagem.replace("'", "''")
            ps_script = (
                "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null;"
                "$template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02);"
                "$textNodes =$template.GetElementsByTagName('text');"
                f"$textNodes.Item(0).AppendChild($template.CreateTextNode('{t_esc}')) >$null;"
                f"$textNodes.Item(1).AppendChild($template.CreateTextNode('{m_esc}')) >$null;"
                "$toast = [Windows.UI.Notifications.ToastNotification]::new($template);"
                "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Valkyrie Health').Show($toast);"
            )
            subprocess.Popen(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception:
            pass


def verificar_pendencias_hoje() -> list:
    if obter_config("notif_ativas", "1") != "1":
        return []

    hoje_str = date.today().isoformat()
    adiados = obter_config(f"notif_adiadas_{hoje_str}", "")
    resumo = obter_resumo_painel()
    pendencias = []

    if obter_config("notif_creatina", "1") == "1" and not resumo.get("creatina") and "creatina" not in adiados:
        pendencias.append({
            "id": "creatina",
            "icone": ft.Icons.SCIENCE_ROUNDED,
            "cor": "#38BDF8",
            "titulo": "Lembrete: Creatina Di\u00e1ria",
            "descricao": "Voc\u00ea ainda n\u00e3o marcou sua dose de creatina hoje. Mantenha a satura\u00e7\u00e3o muscular!",
            "acao_txt": "Tomei Creatina \u2713",
        })

    if obter_config("notif_treino", "1") == "1" and not resumo.get("treinou_hoje") and "treino" not in adiados:
        treino_nome = resumo.get("treino_hoje", "Treino do Dia")
        pendencias.append({
            "id": "treino",
            "icone": ft.Icons.FITNESS_CENTER_ROUNDED,
            "cor": COR_DESTAQUE,
            "titulo": "Pend\u00eancia: Treino de Hoje",
            "descricao": f"{treino_nome} ainda n\u00e3o foi conclu\u00eddo hoje.",
            "acao_txt": "Marcar Treino Feito \u2713",
        })

    if pendencias:
        hora_alvo = obter_config("notif_horario", "18:00")
        agora_str = datetime.now().strftime("%H:%M")
        if agora_str >= hora_alvo:
            itens_txt = " e ".join(p["id"].capitalize() for p in pendencias)
            disparar_notificacao_nativa(
                "Valkyrie Health \u2022 Lembrete Di\u00e1rio",
                f"Pend\u00eancia de hoje: {itens_txt}. Abra o app para dar o feito!",
            )

    return pendencias


def construir_banner_notificacoes(page: ft.Page, on_atualizar) -> ft.Column:
    pendencias = verificar_pendencias_hoje()
    if not pendencias:
        return ft.Column(visible=False)

    escuro = obter_config("tema", "dark") == "dark"
    bg_card = "#1B222D" if escuro else "#FFF7ED"
    txt_cor = "#F8FAFC" if escuro else "#0F172A"
    sub_cor = "#CBD5E1" if escuro else "#475569"

    def concluir_pendencia(item_id: str):
        if item_id == "creatina":
            alternar_creatina()
            mostrar_aviso(page, "Creatina marcada como feita hoje! \u2713")
        elif item_id == "treino":
            marcar_treino_hoje_concluido()
            mostrar_aviso(page, "Treino de hoje marcado como conclu\u00eddo! \u2713")
        on_atualizar()

    def adiar_pendencia(item_id: str):
        hoje_str = date.today().isoformat()
        atual = obter_config(f"notif_adiadas_{hoje_str}", "")
        salvar_config(f"notif_adiadas_{hoje_str}", f"{atual},{item_id}")
        on_atualizar()

    cards = []
    for p in pendencias:
        cards.append(
            ft.Container(
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Icon(p["icone"], color=p["cor"], size=18),
                                ft.Text(p["titulo"], size=12, weight=ft.FontWeight.BOLD, color=p["cor"], expand=True),
                                ft.IconButton(
                                    icon=ft.Icons.CLOSE_ROUNDED,
                                    icon_size=16,
                                    tooltip="Ocultar por hoje",
                                    on_click=lambda e, pid=p["id"]: adiar_pendencia(pid),
                                ),
                            ],
                            spacing=6,
                        ),
                        ft.Text(p["descricao"], size=11, color=sub_cor),
                        ft.Row(
                            [
                                ft.FilledButton(
                                    p["acao_txt"],
                                    icon=ft.Icons.CHECK_CIRCLE_ROUNDED,
                                    bgcolor="#166534",
                                    color=ft.Colors.WHITE,
                                    height=34,
                                    on_click=lambda e, pid=p["id"]: concluir_pendencia(pid),
                                    expand=True,
                                ),
                            ]
                        ),
                    ],
                    spacing=6,
                ),
                bgcolor=bg_card,
                padding=10,
                border_radius=10,
                border=ft.Border.all(1.2, p["cor"]),
            )
        )

    return ft.Column(cards, spacing=8)
