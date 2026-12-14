import sqlite3
import flet as ft
from core.dashboard_manager import (
    adicionar_agua, alternar_creatina, alternar_treino_hoje,
    avancar_semana_e_sincronizar, marcar_treino_hoje_concluido,
    obter_resumo_painel, obter_sessao_treino_hoje,
)
from core.settings_manager import obter_config
from views.treino_player import build_trainer_view
from views.ui_components import mostrar_aviso

COR_VERDE = "#4ADE80"
COR_DESTAQUE = "#E85D3F"



def _obter_telemetria_ultima_medida() -> dict:
    dados = {"peso": None, "bf": None, "rcq": None}
    try:
        from core.body_diagnostics import garantir_tabela_medidas
        garantir_tabela_medidas()
        con = sqlite3.connect("vitalis.db")
        con.row_factory = sqlite3.Row
        row = con.execute(
            "SELECT * FROM medidas_corporais ORDER BY data_registro DESC, id DESC LIMIT 1"
        ).fetchone()
        con.close()
        if row:
            r = dict(row)
            peso = r.get("peso_kg")
            bf = r.get("bf_pct")
            rcq = r.get("rcq")
            if (rcq is None or float(rcq or 0) <= 0) and r.get("cintura_cm") and r.get("quadril_cm"):
                try:
                    q = float(r["quadril_cm"])
                    if q > 0:
                        rcq = round(float(r["cintura_cm"]) / q, 2)
                except Exception:
                    pass
            dados["peso"] = float(peso) if peso is not None and float(peso) > 0 else None
            dados["bf"] = float(bf) if bf is not None and float(bf) > 0 else None
            dados["rcq"] = float(rcq) if rcq is not None and float(rcq) > 0 else None
    except Exception:
        pass
    return dados

def build_view(page: ft.Page, on_refresh=None) -> ft.Container:
    _ult_med = _obter_telemetria_ultima_medida()
    _peso_txt = f"{_ult_med['peso']:.1f} kg" if isinstance(_ult_med, dict) and _ult_med.get("peso") is not None else "--"
    _bf_txt = f"{_ult_med['bf']:.1f}%" if _ult_med["bf"] is not None else "--"
    _rcq_txt = f"{_ult_med['rcq']:.2f}" if _ult_med["rcq"] is not None else "--"
    _gordura_rcq_txt = f"{_bf_txt} • {_rcq_txt}"

    escuro = obter_config("tema", "dark") == "dark"
    pal = {
        "card": "#1E222A" if escuro else ft.Colors.WHITE,
        "subcard": "#262B35" if escuro else ft.Colors.GREY_100,
        "borda": "#323846" if escuro else ft.Colors.GREY_300,
        "texto": "#F8FAFC" if escuro else ft.Colors.GREY_900,
        "sub": "#CBD5E1" if escuro else ft.Colors.GREY_700,
    }
    container_raiz = ft.Container()

    def atualizar_global():
        if on_refresh:
            on_refresh()
        else:
            mostrar_dashboard()
            page.update()

    def abrir_treinador(e=None):
        sessao = obter_sessao_treino_hoje()
        if not sessao.get("tem_plano"):
            mostrar_aviso(page, "Gere primeiro seu plano de semanas em Treinos > Treino Inteligente!")
            return

        def concluir_dia():
            marcar_treino_hoje_concluido()
            mostrar_aviso(page, f"Treino da Semana {sessao['semana']}/{sessao['total_semanas']} registrado no Painel!")
            atualizar_global()

        container_raiz.content = build_trainer_view(
            page=page,
            sessao_hoje=sessao,
            on_voltar=lambda: (mostrar_dashboard(), page.update()),
            on_concluir_dia=concluir_dia,
        )
        page.update()

    def mostrar_dashboard():
        d = obter_resumo_painel()
        sessao = obter_sessao_treino_hoje()
        qtd_ex = len(sessao.get("exercicios", []))
        feitos_player = len(sessao.get("progresso_player", {}).get("concluidos", []))

        def card(conteudo: ft.Control, borda: str = None, on_click=None) -> ft.Container:
            return ft.Container(
                content=conteudo, bgcolor=pal["card"], padding=14, border_radius=12,
                border=ft.Border.all(1.2 if borda else 1, borda or pal["borda"]),
                on_click=on_click,
            )

        def avancar_sem(e):
            c = avancar_semana_e_sincronizar()
            mostrar_aviso(page, f"Semana {c['semana_atual']} de {c['total_semanas']} ativada! Cargas e Treinador Guiado atualizados.")
            atualizar_global()

        if d["tem_ciclo"]:
            titulo_ciclo = f"PLANO DE {d['total_semanas']} SEMANAS ({d['total_dias']} DIAS)"
            badge_sem = f"Sem. {d['semana_atual']}/{d['total_semanas']}"
            status_txt = "Plano conclu\u00eddo! Gere o pr\u00f3ximo ciclo em Treinos." if d["expirado"] else f"{d['concluidos']} de {d['total_dias']} dias \u2022 Faltam {d['restantes']} dias"
            sub_ciclo = f"{d['bloco_atual']} \u2022 T\u00e9rmino: {d['data_fim']}"
        else:
            titulo_ciclo, badge_sem = "CICLO DE TREINO", "Sem plano"
            status_txt = "Nenhum plano gerado no momento"
            sub_ciclo = "Acesse Treinos > Treino Inteligente e gere seu plano de semanas."

        controles_ciclo = [
            ft.Row([
                ft.Icon(ft.Icons.BOLT_ROUNDED, color=COR_VERDE, size=20),
                ft.Text(titulo_ciclo, size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True),
                ft.Container(content=ft.Text(badge_sem, size=11, weight=ft.FontWeight.BOLD, color=pal["texto"]), bgcolor=pal["subcard"], padding=6, border_radius=8),
            ], spacing=6),
            ft.Text(status_txt, size=14, weight=ft.FontWeight.BOLD, color=pal["texto"]),
            ft.ProgressBar(value=d["progresso"], color=COR_DESTAQUE if d["expirado"] else COR_VERDE, bgcolor=pal["subcard"], height=8, border_radius=6),
            ft.Text(sub_ciclo, size=11, color=pal["sub"]),
        ]
        if d["tem_ciclo"] and d["semana_atual"] < d["total_semanas"]:
            controles_ciclo.append(
                ft.OutlinedButton(
                    f"Avan\u00e7ar para Semana {d['semana_atual'] + 1} de {d['total_semanas']} (Progredir Cargas) \u2794",
                    icon=ft.Icons.TRENDING_UP_ROUNDED,
                    on_click=avancar_sem,
                    width=500,
                )
            )
        card_ciclo = card(ft.Column(controles_ciclo, spacing=8), borda=COR_DESTAQUE if d["expirado"] else COR_VERDE if d["tem_ciclo"] else None)

        bolinhas = [
            ft.Column([
                ft.Container(
                    content=ft.Icon(ft.Icons.CHECK_ROUNDED if it["feito"] else ft.Icons.CIRCLE_OUTLINED, size=16, color="#0F172A" if it["feito"] else pal["sub"]),
                    width=34, height=34, border_radius=17, bgcolor=COR_VERDE if it["feito"] else pal["subcard"],
                    border=ft.Border.all(1.5, COR_VERDE if it["hoje"] else pal["borda"]), alignment=ft.Alignment(0, 0),
                ),
                ft.Text(it["dia"], size=11, weight=ft.FontWeight.BOLD if it["hoje"] else ft.FontWeight.W_500, color=COR_VERDE if it["hoje"] else pal["sub"]),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4)
            for it in d["semana"]
        ]
        card_semana = card(ft.Column([ft.Row([ft.Text("CONSIST\u00caNCIA SEMANAL", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True), ft.Text(f"{d['dias_feitos_semana']}/7 dias", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"])]), ft.Row(bolinhas, alignment=ft.MainAxisAlignment.SPACE_BETWEEN)], spacing=10))

        if not d["tem_ciclo"]:
            titulo_hoje_hdr = "TREINO DE HOJE"
            sub_hoje = "Gere um plano em Treinos > Treino Inteligente para liberar o Treinador Guiado."
            txt_btn_player = "Aguardando Plano de Treino"
        else:
            titulo_hoje_hdr = f"TREINO DE HOJE \u2022 SEMANA {d['semana_atual']}/{d['total_semanas']}"
            if qtd_ex:
                prog_txt = f" ({feitos_player}/{qtd_ex} conclu\u00eddos hoje)" if feitos_player else ""
                sub_hoje = f"{qtd_ex} exerc\u00edcios guiados 4D{prog_txt} \u2022 Toque para abrir"
            else:
                sub_hoje = "Sess\u00e3o guiada de cardio/recupera\u00e7\u00e3o \u2022 Toque para abrir"
            txt_btn_player = "Continuar Treinador Guiado \u25b6" if feitos_player else "Abrir Treinador Guiado \u25b6"

        card_hoje = card(
            ft.Column([
                ft.Row([
                    ft.Text(titulo_hoje_hdr, size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True),
                    ft.Icon(ft.Icons.OPEN_IN_NEW_ROUNDED, color=COR_VERDE, size=18),
                ]),
                ft.Text(d["treino_hoje"], size=14, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                ft.Text(sub_hoje, size=11, color=pal["sub"]),
                ft.Row([
                    ft.FilledButton(
                        txt_btn_player,
                        icon=ft.Icons.PLAY_ARROW_ROUNDED,
                        bgcolor=COR_DESTAQUE if d["tem_ciclo"] else pal["subcard"],
                        color=ft.Colors.WHITE if d["tem_ciclo"] else pal["sub"],
                        on_click=abrir_treinador,
                        expand=True,
                    ),
                    ft.IconButton(
                        ft.Icons.CHECK_CIRCLE_ROUNDED if d["treinou_hoje"] else ft.Icons.CHECK_CIRCLE_OUTLINE,
                        icon_color=COR_VERDE if d["treinou_hoje"] else pal["sub"],
                        tooltip="Marcar/Desmarcar treino conclu\u00eddo",
                        on_click=lambda e: (alternar_treino_hoje(), atualizar_global()),
                    ),
                ], spacing=6),
            ], spacing=6),
            borda=COR_VERDE if d["treinou_hoje"] else None,
            on_click=abrir_treinador,
        )

        card_corpo = card(ft.Column([
            ft.Text("TELEMETRIA CORPORAL & META VINCULADA", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE),
            ft.Row([
                ft.Container(content=ft.Column([ft.Text("Peso Atual", size=11, color=pal["sub"]), ft.Text(d["peso_atual"], size=15, weight=ft.FontWeight.BOLD, color=pal["texto"]), ft.Text(f"Meta: {d['meta_peso']} kg", size=11, color=COR_VERDE)], spacing=2), bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True),
                ft.Container(content=ft.Column([ft.Text("Gordura / RCQ", size=11, color=pal["sub"]), ft.Text(f"{d['bf_atual']} \u2022 {d['rcq_atual']}", size=15, weight=ft.FontWeight.BOLD, color=pal["texto"]), ft.Text(f"Meta BF: {d['meta_bf']}%", size=11, color=COR_VERDE)], spacing=2), bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True),
            ], spacing=8),
        ], spacing=8))

        card_habitos = card(ft.Column([
            ft.Row([ft.Text("HIDRATA\u00c7\u00c3O & SUPLEMENTA\u00c7\u00c3O", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True), ft.Text(f"{d['agua_ml']} / {d['meta_agua']} ml", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"])]),
            ft.ProgressBar(value=min(1.0, d["agua_ml"] / max(1, d["meta_agua"])), color="#38BDF8", bgcolor=pal["subcard"], height=7, border_radius=6),
            ft.Row([
                ft.OutlinedButton("+250 ml \u00c1gua", icon=ft.Icons.WATER_DROP_OUTLINED, on_click=lambda e: (adicionar_agua(250), atualizar_global()), expand=True),
                ft.FilledButton("Creatina \u2713" if d["creatina"] else "Creatina", icon=ft.Icons.CHECK_ROUNDED if d["creatina"] else ft.Icons.SCIENCE_OUTLINED, bgcolor="#166534" if d["creatina"] else pal["subcard"], color=ft.Colors.WHITE if d["creatina"] else pal["texto"], on_click=lambda e: (alternar_creatina(), atualizar_global()), expand=True),
            ], spacing=8),
        ], spacing=8))

        container_raiz.content = ft.Column([card_ciclo, card_semana, card_hoje, card_corpo, card_habitos], spacing=10)

    mostrar_dashboard()
    return ft.SafeArea(
        content=container_raiz,
        expand=True,
    )
