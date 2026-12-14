from datetime import date
import flet as ft
from core.dashboard_manager import obter_resumo_painel
from core.notifications_manager import disparar_notificacao_nativa
from core.settings_manager import obter_config, salvar_config
from views.ui_components import mostrar_aviso

COR_VERDE = "#4ADE80"
COR_DESTAQUE = "#E85D3F"
VERSAO_APP = "1.0.0"

METAS_PADRAO = {
    "meta_peso_kg": "56",
    "meta_bf_pct": "22",
    "meta_agua_ml": "2500",
}


def _abrir_dialogo(page: ft.Page, dlg: ft.AlertDialog):
    if hasattr(page, "open"):
        try:
            page.open(dlg)
            return
        except Exception:
            pass
    if dlg not in page.overlay:
        page.overlay.append(dlg)
    dlg.open = True
    page.update()


def _fechar_dialogo(page: ft.Page, dlg: ft.AlertDialog):
    dlg.open = False
    if hasattr(page, "close"):
        try:
            page.close(dlg)
        except Exception:
            pass
    page.update()


def build_view(page: ft.Page, on_refresh=None, on_voltar=None) -> ft.Column:
    escuro = obter_config("tema", "dark") == "dark"
    pal = {
        "card": "#1E222A" if escuro else ft.Colors.WHITE,
        "subcard": "#262B35" if escuro else ft.Colors.GREY_100,
        "borda": "#323846" if escuro else ft.Colors.GREY_300,
        "texto": "#F8FAFC" if escuro else ft.Colors.GREY_900,
        "sub": "#CBD5E1" if escuro else ft.Colors.GREY_700,
    }

    def card(conteudo: ft.Control, borda: str = None) -> ft.Container:
        return ft.Container(
            content=conteudo,
            bgcolor=pal["card"],
            padding=14,
            border_radius=12,
            border=ft.Border.all(1.2 if borda else 1, borda or pal["borda"]),
        )

    def repintar():
        if on_refresh:
            on_refresh()
        else:
            page.update()

    # 1. Aparencia & Tema Visual
    def aplicar_tema(novo_tema: str):
        salvar_config("tema", novo_tema)
        eh_escuro = (novo_tema == "dark")
        page.theme_mode = ft.ThemeMode.DARK if eh_escuro else ft.ThemeMode.LIGHT
        page.bgcolor = "#12151B" if eh_escuro else "#F4F6F9"
        mostrar_aviso(page, f"Tema {'Escuro (Valkyrie Dark)' if eh_escuro else 'Claro'} ativado!")
        repintar()

    btn_escuro = ft.FilledButton(
        "Escuro",
        icon=ft.Icons.DARK_MODE_ROUNDED,
        bgcolor="#16A34A" if escuro else pal["subcard"],
        color=ft.Colors.WHITE if escuro else pal["texto"],
        on_click=lambda e: aplicar_tema("dark"),
        expand=True,
    )
    btn_claro = ft.FilledButton(
        "Claro",
        icon=ft.Icons.LIGHT_MODE_ROUNDED,
        bgcolor="#16A34A" if not escuro else pal["subcard"],
        color=ft.Colors.WHITE if not escuro else pal["texto"],
        on_click=lambda e: aplicar_tema("light"),
        expand=True,
    )

    # 2. Notificacoes & Lembretes Diarios
    resumo = obter_resumo_painel()
    notif_on = obter_config("notif_ativas", "1") == "1"
    notif_creatina_on = obter_config("notif_creatina", "1") == "1"
    notif_treino_on = obter_config("notif_treino", "1") == "1"
    hora_salva = str(obter_config("notif_horario", "18:00"))

    def linha_rotina_notif(icone, cor_ic, titulo: str, subtitulo: str, status_hoje: str, cor_status: str, chave_cfg: str, ativo: bool) -> ft.Container:
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(icone, color=cor_ic, size=20),
                    ft.Column(
                        [
                            ft.Text(titulo, size=12, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                            ft.Text(subtitulo, size=10, color=pal["sub"]),
                            ft.Text(status_hoje, size=10, weight=ft.FontWeight.BOLD, color=cor_status),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.Switch(
                        value=ativo,
                        active_color=cor_ic,
                        on_change=lambda e, k=chave_cfg: (salvar_config(k, "1" if e.control.value else "0"), repintar()),
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
            ),
            bgcolor=pal["subcard"],
            padding=10,
            border_radius=10,
            border=ft.Border.all(1, pal["borda"]),
        )

    linha_geral = linha_rotina_notif(
        ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED,
        COR_VERDE,
        "Alertas Inteligentes no App & Windows",
        "Exibe lembretes interativos para dar o feito no dia",
        "Sistema Ativo" if notif_on else "Sistema Pausado",
        COR_VERDE if notif_on else pal["sub"],
        "notif_ativas",
        notif_on,
    )

    linha_creatina = linha_rotina_notif(
        ft.Icons.SCIENCE_ROUNDED,
        "#38BDF8",
        "Creatina Di\u00e1ria",
        "Alerta caso a dose ainda n\u00e3o tenha sido registrada",
        "Hoje: Feito \u2713" if resumo.get("creatina") else "Hoje: Pendente",
        COR_VERDE if resumo.get("creatina") else "#FBBF24",
        "notif_creatina",
        notif_creatina_on,
    )

    linha_treino = linha_rotina_notif(
        ft.Icons.FITNESS_CENTER_ROUNDED,
        COR_DESTAQUE,
        "Treino do Dia",
        "Alerta caso a sess\u00e3o programada ainda n\u00e3o esteja conclu\u00edda",
        "Hoje: Conclu\u00eddo \u2713" if resumo.get("treinou_hoje") else "Hoje: Pendente",
        COR_VERDE if resumo.get("treinou_hoje") else COR_DESTAQUE,
        "notif_treino",
        notif_treino_on,
    )

    tf_hora_notif = ft.TextField(
        value=hora_salva,
        hint_text="Ex: 18:00",
        text_align=ft.TextAlign.CENTER,
        content_padding=ft.Padding.symmetric(vertical=12, horizontal=12),
        width=110,
    )

    def salvar_e_testar_notif(e):
        hoje_str = date.today().isoformat()
        hora_val = (tf_hora_notif.value or "18:00").strip()
        salvar_config("notif_horario", hora_val)
        salvar_config(f"notif_adiadas_{hoje_str}", "")
        salvar_config(f"notif_nativa_{hoje_str}_Valkyrie Hea", "")
        disparar_notificacao_nativa(
            "Valkyrie Health \u2022 Lembrete Ativo",
            "Alertas configurados para Creatina e Treino pendentes!",
        )
        mostrar_aviso(page, f"Hor\u00e1rio ({hora_val}) salvo e notifica\u00e7\u00e3o enviada!")
        repintar()

    box_horario = ft.Container(
        content=ft.Column(
            [
                ft.Text("Hor\u00e1rio do Alerta Autom\u00e1tico (Windows)", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                ft.Text("Se Creatina ou Treino estiverem pendentes ap\u00f3s este hor\u00e1rio, o Windows dispara o aviso:", size=11, color=pal["sub"]),
                ft.Row(
                    [
                        tf_hora_notif,
                        ft.FilledButton(
                            "Salvar & Testar",
                            icon=ft.Icons.SEND_ROUNDED,
                            bgcolor="#166534",
                            color=ft.Colors.WHITE,
                            height=44,
                            on_click=salvar_e_testar_notif,
                            expand=True,
                        ),
                    ],
                    spacing=10,
                ),
            ],
            spacing=6,
        ),
        bgcolor=pal["subcard"],
        padding=10,
        border_radius=10,
        border=ft.Border.all(1, pal["borda"]),
    )

    # 3. Metas Pessoais (Salvar + Excluir Inteligente)
    tf_agua = ft.TextField(
        label="Meta Di\u00e1ria de \u00c1gua (ml)",
        value=str(obter_config("meta_agua_ml", METAS_PADRAO["meta_agua_ml"])),
        keyboard_type=ft.KeyboardType.NUMBER,
        dense=True,
        expand=True,
    )
    tf_peso_meta = ft.TextField(
        label="Meta de Peso (kg)",
        value=str(obter_config("meta_peso_kg", METAS_PADRAO["meta_peso_kg"])),
        keyboard_type=ft.KeyboardType.NUMBER,
        dense=True,
        expand=True,
    )
    tf_bf_meta = ft.TextField(
        label="Meta de % Gordura",
        value=str(obter_config("meta_bf_pct", METAS_PADRAO["meta_bf_pct"])),
        keyboard_type=ft.KeyboardType.NUMBER,
        dense=True,
        expand=True,
    )

    def salvar_metas(e):
        if (tf_agua.value or "").strip():
            salvar_config("meta_agua_ml", tf_agua.value.strip())
        if (tf_peso_meta.value or "").strip():
            salvar_config("meta_peso_kg", tf_peso_meta.value.strip().replace(",", "."))
        if (tf_bf_meta.value or "").strip():
            salvar_config("meta_bf_pct", tf_bf_meta.value.strip().replace(",", "."))
        mostrar_aviso(page, "Metas pessoais salvas e sincronizadas com o Painel!")
        repintar()

    def confirmar_exclusao_metas(e):
        snapshot_anterior = {
            "meta_peso_kg": str(obter_config("meta_peso_kg", METAS_PADRAO["meta_peso_kg"])),
            "meta_bf_pct": str(obter_config("meta_bf_pct", METAS_PADRAO["meta_bf_pct"])),
            "meta_agua_ml": str(obter_config("meta_agua_ml", METAS_PADRAO["meta_agua_ml"])),
        }

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Excluir Metas Personalizadas?"),
            content=ft.Text(
                "Escolha como deseja redefinir suas metas:\n\n"
                "\u2022 Zerar Campos: limpa os valores atuais para voc\u00ea digitar novas metas do zero (mantendo 2000 ml de \u00e1gua como seguran\u00e7a no Painel).\n"
                "\u2022 Restaurar Padr\u00e3o: retorna aos valores base recomendados (56 kg \u2022 22% BF \u2022 2500 ml)."
            ),
        )

        def acao_zerar(ev):
            _fechar_dialogo(page, dlg)
            salvar_config("meta_peso_kg", "0")
            salvar_config("meta_bf_pct", "0")
            salvar_config("meta_agua_ml", "2000")
            tf_peso_meta.value = ""
            tf_bf_meta.value = ""
            tf_agua.value = ""
            mostrar_aviso(page, "Metas exclu\u00eddas! Preencha novos objetivos quando desejar.")
            repintar()

        def acao_restaurar_padrao(ev):
            _fechar_dialogo(page, dlg)
            for k, v in METAS_PADRAO.items():
                salvar_config(k, v)
            tf_peso_meta.value = METAS_PADRAO["meta_peso_kg"]
            tf_bf_meta.value = METAS_PADRAO["meta_bf_pct"]
            tf_agua.value = METAS_PADRAO["meta_agua_ml"]
            mostrar_aviso(page, "Metas restauradas para o padr\u00e3o (56 kg / 22% BF / 2500 ml)!")
            repintar()

        dlg.actions = [
            ft.TextButton("Cancelar", on_click=lambda ev: _fechar_dialogo(page, dlg)),
            ft.OutlinedButton("Restaurar Padr\u00e3o", icon=ft.Icons.RESTORE_ROUNDED, on_click=acao_restaurar_padrao),
            ft.FilledButton("Excluir / Zerar", icon=ft.Icons.DELETE_OUTLINE_ROUNDED, bgcolor="#DC2626", color=ft.Colors.WHITE, on_click=acao_zerar),
        ]
        _abrir_dialogo(page, dlg)

    cabecalho = [
        ft.Icon(ft.Icons.SETTINGS_ROUNDED, color=COR_VERDE, size=22),
        ft.Text("CONFIGURA\u00c7\u00d5ES DO SISTEMA", size=14, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True),
    ]
    if on_voltar:
        cabecalho.insert(0, ft.IconButton(ft.Icons.ARROW_BACK_ROUNDED, tooltip="Voltar", on_click=lambda e: on_voltar()))

    card_aparencia = card(
        ft.Column([
            ft.Text("APAR\u00caNCIA & TEMA VISUAL", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE),
            ft.Text("Alterne entre o modo noturno de alta performance e o modo claro:", size=12, color=pal["sub"]),
            ft.Row([btn_escuro, btn_claro], spacing=8),
        ], spacing=8),
        borda=COR_VERDE,
    )

    card_notif = card(
        ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED, color=COR_VERDE, size=18),
                ft.Text("NOTIFICA\u00c7\u00d5ES & LEMBRETES DI\u00c1RIOS", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True),
            ]),
            linha_geral,
            linha_creatina,
            linha_treino,
            box_horario,
        ], spacing=8),
        borda=COR_VERDE if notif_on else None,
    )

    card_metas = card(
        ft.Column([
            ft.Text("METAS PESSOAIS", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE),
            ft.Row([tf_peso_meta, tf_bf_meta], spacing=8),
            tf_agua,
            ft.FilledButton(
                "Salvar Metas",
                icon=ft.Icons.SAVE_ROUNDED,
                bgcolor=COR_DESTAQUE,
                color=ft.Colors.WHITE,
                on_click=salvar_metas,
                width=500,
            ),
            ft.OutlinedButton(
                "Excluir Metas",
                icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                icon_color="#F87171",
                on_click=confirmar_exclusao_metas,
                width=500,
            ),
        ], spacing=8)
    )

    card_sobre = card(
        ft.Column([
            ft.Row([
                ft.Icon(ft.Icons.SHIELD_ROUNDED, color=COR_DESTAQUE, size=20),
                ft.Text("SOBRE O APLICATIVO", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"], expand=True),
                ft.Container(
                    content=ft.Text(f"v{VERSAO_APP}", size=11, weight=ft.FontWeight.BOLD, color=COR_VERDE),
                    bgcolor=pal["subcard"],
                    padding=ft.Padding.symmetric(vertical=4, horizontal=10),
                    border_radius=8,
                ),
            ]),
            ft.Text(f"Valkyrie Health \u2022 Vers\u00e3o {VERSAO_APP}", size=13, weight=ft.FontWeight.BOLD, color=pal["texto"]),
            ft.Text("Sistema integrado de antropometria, periodiza\u00e7\u00e3o inteligente e acompanhamento de performance.", size=11, color=pal["sub"]),
        ], spacing=6)
    )

    return ft.Column([ft.Row(cabecalho), card_aparencia, card_notif, card_metas, card_sobre], spacing=10)
