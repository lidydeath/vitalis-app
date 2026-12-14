import flet as ft
from pathlib import Path
from core.settings_manager import exportar_backup_json, obter_config, salvar_config
from core.workout_cycles import obter_ciclo_ativo
from views.ui_components import mostrar_aviso

COR_DESTAQUE = "#E85D3F"


def _paleta(escuro: bool) -> dict:
    if escuro:
        return {
            "card": "#1E222A",
            "subcard": "#262B35",
            "borda": "#323846",
            "texto": ft.Colors.WHITE,
            "subtexto": ft.Colors.GREY_400,
        }
    return {
        "card": ft.Colors.WHITE,
        "subcard": ft.Colors.GREY_100,
        "borda": ft.Colors.GREY_300,
        "texto": ft.Colors.GREY_900,
        "subtexto": ft.Colors.GREY_600,
    }


def _icone_valkyrie(tamanho: int = 54) -> ft.Control:
    if Path("assets/icon.png").exists():
        return ft.Image(src="icon.png", width=tamanho, height=tamanho, fit="cover", border_radius=12)
    return ft.Container(
        content=ft.Icon(ft.Icons.SHIELD_ROUNDED, color=COR_DESTAQUE, size=int(tamanho * 0.6)),
        width=tamanho,
        height=tamanho,
        bgcolor="#262B35",
        border_radius=12,
        alignment=ft.Alignment(0, 0),
    )

def _item_linha(icone, titulo: str, subtitulo: str, pal: dict, direita: ft.Control = None, on_click=None) -> ft.Container:
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icone, color="#4ADE80", size=20),
                ft.Column(
                    [
                        ft.Text(titulo, size=13, weight=ft.FontWeight.W_600, color=pal["texto"]),
                        ft.Text(subtitulo, size=11, color="#4ADE80"),
                    ],
                    spacing=1,
                    expand=True,
                ),
                direita if direita else ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, color="#4ADE80", size=18),
            ],
            spacing=10,
        ),
        padding=10,
        on_click=on_click,
    )


def build_view(page: ft.Page, on_refresh) -> ft.Column:
    escuro = obter_config("tema", "dark") == "dark"
    notif_ativa = obter_config("notificacoes", "1") == "1"
    pal = _paleta(escuro)
    ciclo = obter_ciclo_ativo()
    bio_txt = f"Biótipo: {ciclo['somatotipo']} • {ciclo['silhueta'].split(' (')[0]}" if ciclo else "Biótipo: Mesomorfo • Silhueta: Ginoide"

    def mudar_tema(novo_escuro: bool):
        def _handler(e):
            salvar_config("tema", "dark" if novo_escuro else "light")
            page.theme_mode = ft.ThemeMode.DARK if novo_escuro else ft.ThemeMode.LIGHT
            on_refresh()
        return _handler

    def alternar_notif(e):
        salvar_config("notificacoes", "1" if e.control.value else "0")
        mostrar_aviso(page, "Notificações ativadas!" if e.control.value else "Notificações pausadas.")

    def fazer_backup(e):
        caminho = exportar_backup_json()
        mostrar_aviso(page, f"Backup salvo: {Path(caminho).name}")

    def card_box(itens: list) -> ft.Container:
        return ft.Container(
            content=ft.Column(itens, spacing=6),
            bgcolor=pal["card"],
            padding=12,
            border_radius=12,
            border=ft.Border.all(1, pal["borda"]),
        )

    btn_escuro = ft.Container(
        content=ft.Row([ft.Icon(ft.Icons.DARK_MODE_OUTLINED, size=18, color=pal["texto"]), ft.Text("Modo Escuro", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"])], alignment=ft.MainAxisAlignment.CENTER, spacing=6),
        bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True, on_click=mudar_tema(True),
        border=ft.Border.all(1.5, COR_DESTAQUE if escuro else pal["borda"]),
    )
    btn_claro = ft.Container(
        content=ft.Row([ft.Icon(ft.Icons.LIGHT_MODE_OUTLINED, size=18, color=pal["texto"]), ft.Text("Modo Claro", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"])], alignment=ft.MainAxisAlignment.CENTER, spacing=6),
        bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True, on_click=mudar_tema(False),
        border=ft.Border.all(1.5, COR_DESTAQUE if not escuro else pal["borda"]),
    )
    badge_icone = ft.Container(
        content=ft.Text("✓ Ícone Atual", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_400 if escuro else ft.Colors.GREEN_800),
        bgcolor="#1B3B2B" if escuro else "#E8F5E9", padding=6, border_radius=12,
    )

    return ft.Column([
        card_box([ft.Row([_icone_valkyrie(54), ft.Column([ft.Text("VALKYRIE APP", size=18, weight=ft.FontWeight.BOLD, color=pal["texto"]), ft.Text("Telemetria & Saúde • v2.1.0", size=12, color="#4ADE80")], spacing=2)], spacing=12)]),
        ft.Text("APARÊNCIA & TEMA", size=11, weight=ft.FontWeight.BOLD, color=pal["subtexto"]),
        card_box([
            ft.Text("Modo de Exibição", size=13, weight=ft.FontWeight.BOLD, color=pal["texto"]),
            ft.Row([btn_escuro, btn_claro], spacing=8),
            ft.Text("Alternar tema do aplicativo (Escuro / Claro)", size=11, color=pal["subtexto"]),
            ft.Divider(height=1, color=pal["borda"]),
            ft.Row([_icone_valkyrie(40), ft.Column([ft.Text("Ícone do Aplicativo", size=13, weight=ft.FontWeight.W_600, color=pal["texto"]), ft.Text("Valkyrie Original", size=11, color=pal["subtexto"])], spacing=1, expand=True), badge_icone], spacing=10),
        ]),
        ft.Text("PERFIL DO USUÁRIO", size=11, weight=ft.FontWeight.BOLD, color=pal["subtexto"]),
        card_box([_item_linha(ft.Icons.PERSON_ROUNDED, "Perfil de Lidiane", bio_txt, pal)]),
        ft.Text("PREFERÊNCIAS DO APP", size=11, weight=ft.FontWeight.BOLD, color=pal["subtexto"]),
        card_box([
            _item_linha(ft.Icons.NOTIFICATIONS_NONE_ROUNDED, "Notificações", "Alertas de ciclo de treino e metas", pal, ft.Switch(value=notif_ativa, active_color=COR_DESTAQUE, on_change=alternar_notif)),
            _item_linha(ft.Icons.STRAIGHTEN_ROUNDED, "Unidades de Medida", "Métricas (kg, cm, min, ml)", pal),
            _item_linha(ft.Icons.STORAGE_ROUNDED, "Banco de Dados", "Arquivo local (vitalis.db) • SQLite", pal, ft.Text("Conectado", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_400)),
        ]),
        ft.Text("SISTEMA", size=11, weight=ft.FontWeight.BOLD, color=pal["subtexto"]),
        card_box([
            _item_linha(ft.Icons.CLOUD_DOWNLOAD_OUTLINED, "Backup & Exportação (.json)", "Salvar cópia completa dos seus dados", pal, on_click=fazer_backup),
            _item_linha(ft.Icons.INFO_OUTLINE_ROUNDED, "Sobre o Valkyrie APP", "Versão 2.1.0 • Telemetria & Saúde", pal),
        ]),
    ], spacing=10)

    def card_box(itens: list) -> ft.Container:
        return ft.Container(
            content=ft.Column(itens, spacing=6),
            bgcolor=pal["card"],
            padding=12,
            border_radius=12,
            border=ft.Border.all(1, pal["borda"]),
        )

    btn_escuro = ft.Container(
        content=ft.Row([ft.Icon(ft.Icons.DARK_MODE_OUTLINED, size=18, color=pal["texto"]), ft.Text("Modo Escuro", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"])], alignment=ft.MainAxisAlignment.CENTER, spacing=6),
        bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True, on_click=mudar_tema(True),
        border=ft.Border.all(1.5, COR_DESTAQUE if escuro else pal["borda"]),
    )
    btn_claro = ft.Container(
        content=ft.Row([ft.Icon(ft.Icons.LIGHT_MODE_OUTLINED, size=18, color=pal["texto"]), ft.Text("Modo Claro", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"])], alignment=ft.MainAxisAlignment.CENTER, spacing=6),
        bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True, on_click=mudar_tema(False),
        border=ft.Border.all(1.5, COR_DESTAQUE if not escuro else pal["borda"]),
    )
    badge_icone = ft.Container(
        content=ft.Text("✓ Ícone Atual", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_400 if escuro else ft.Colors.GREEN_800),
        bgcolor="#1B3B2B" if escuro else "#E8F5E9", padding=6, border_radius=12,
    )

    return ft.Column([
        card_box([ft.Row([_icone_valkyrie(54), ft.Column([ft.Text("VALKYRIE APP", size=18, weight=ft.FontWeight.BOLD, color=pal["texto"]), ft.Text("Telemetria & Saúde • v2.1.0", size=12, color=pal["subtexto"])], spacing=2)], spacing=12)]),
        ft.Text("APARÊNCIA & TEMA", size=11, weight=ft.FontWeight.BOLD, color=pal["subtexto"]),
        card_box([
            ft.Text("Modo de Exibição", size=13, weight=ft.FontWeight.BOLD, color=pal["texto"]),
            ft.Row([btn_escuro, btn_claro], spacing=8),
            ft.Text("Alternar tema do aplicativo (Escuro / Claro)", size=11, color=pal["subtexto"]),
            ft.Divider(height=1, color=pal["borda"]),
            ft.Row([_icone_valkyrie(40), ft.Column([ft.Text("Ícone do Aplicativo", size=13, weight=ft.FontWeight.W_600, color=pal["texto"]), ft.Text("Valkyrie Original", size=11, color=pal["subtexto"])], spacing=1, expand=True), badge_icone], spacing=10),
        ]),
        ft.Text("PERFIL DO USUÁRIO", size=11, weight=ft.FontWeight.BOLD, color=pal["subtexto"]),
        card_box([_item_linha(ft.Icons.PERSON_ROUNDED, "Perfil de Lidiane", bio_txt, pal)]),
        ft.Text("PREFERÊNCIAS DO APP", size=11, weight=ft.FontWeight.BOLD, color=pal["subtexto"]),
        card_box([
            _item_linha(ft.Icons.NOTIFICATIONS_NONE_ROUNDED, "Notificações", "Alertas de ciclo de treino e metas", pal, ft.Switch(value=notif_ativa, active_color=COR_DESTAQUE, on_change=alternar_notif)),
            _item_linha(ft.Icons.STRAIGHTEN_ROUNDED, "Unidades de Medida", "Métricas (kg, cm, min, ml)", pal),
            _item_linha(ft.Icons.STORAGE_ROUNDED, "Banco de Dados", "Arquivo local (vitalis.db) • SQLite", pal, ft.Text("Conectado", size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_400)),
        ]),
        ft.Text("SISTEMA", size=11, weight=ft.FontWeight.BOLD, color=pal["subtexto"]),
        card_box([
            _item_linha(ft.Icons.CLOUD_DOWNLOAD_OUTLINED, "Backup & Exportação (.json)", "Salvar cópia completa dos seus dados", pal, on_click=fazer_backup),
            _item_linha(ft.Icons.INFO_OUTLINE_ROUNDED, "Sobre o Valkyrie APP", "Versão 2.1.0 • Telemetria & Saúde", pal),
        ]),
    ], spacing=10)
