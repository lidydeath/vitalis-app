import json
import flet as ft
from core.settings_manager import obter_config, salvar_config
from core.workout_cycles import (
    FASES_TREINO, avancar_semana_ciclo, excluir_ciclo_ativo,
    extrair_semanas, iniciar_ciclo, obter_ciclo_ativo,
)
from core.workout_generator import (
    BIOTIPOS, OBJETIVOS_TREINO, OPCOES_DISTRIBUICAO, OPCOES_POSTURA,
    PRAZOS_OBJETIVO, SILHUETAS, gerar_treino_cientifico,
)
from views.treino_ciclo_ui import build_tabela_semanal
from views.ui_components import mostrar_aviso

COR_VERDE = "#4ADE80"
COR_DESTAQUE = "#E85D3F"

EXEMPLO_META = (
    "Chegar a 56kg com 22% de gordura em 16 semanas, ajustar minha postura que est\u00e1 torta "
    "e melhorar o formato do corpo (tri\u00e2ngulo invertido), focando mais em inferiores."
)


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


def build_view(page: ft.Page, on_refresh=None) -> ft.Column:
    escuro = obter_config("tema", "dark") == "dark"
    cor_card = "#1E222A" if escuro else ft.Colors.WHITE
    cor_subcard = "#262B35" if escuro else ft.Colors.GREY_100
    cor_borda = "#323846" if escuro else ft.Colors.GREY_300
    cor_texto = "#F8FAFC" if escuro else ft.Colors.GREY_900
    cor_sub = "#E2E8F0" if escuro else ft.Colors.GREY_800
    cor_prog = "#80CBC4" if escuro else ft.Colors.TEAL_800

    ciclo = obter_ciclo_ativo()
    salvo_raw = obter_config("plano_treino_json", "")
    plano_inicial = json.loads(salvo_raw) if salvo_raw else None
    if plano_inicial and ciclo and ciclo.get("semana_atual"):
        plano_inicial["semana_atual"] = ciclo["semana_atual"]

    base_ref = plano_inicial or {}
    primeira_fase = (list(FASES_TREINO.keys())[0] if isinstance(FASES_TREINO, dict) else FASES_TREINO[0]) if FASES_TREINO else "Fase 1 \u2022 Base & Adapta\u00e7\u00e3o"

    dd_objetivo = ft.Dropdown(label="Objetivo Principal", value=base_ref.get("objetivo", OBJETIVOS_TREINO[0]), options=[ft.dropdown.Option(o) for o in OBJETIVOS_TREINO], dense=True)
    tf_peso_alvo = ft.TextField(label="Peso Alvo (kg)", value=str(base_ref.get("peso_alvo", "56")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    tf_bf_alvo = ft.TextField(label="% Gordura Alvo", value=str(base_ref.get("bf_alvo", "22")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    dd_prazo = ft.Dropdown(label="Dura\u00e7\u00e3o do Plano / Prazo", value=base_ref.get("prazo", PRAZOS_OBJETIVO[3]), options=[ft.dropdown.Option(p) for p in PRAZOS_OBJETIVO], dense=True)
    val_postura = base_ref.get("postura") if base_ref.get("postura") in OPCOES_POSTURA else OPCOES_POSTURA[0]
    dd_postura = ft.Dropdown(label="Corre\u00e7\u00e3o Postural & Simetria Anat\u00f4mica", value=val_postura, options=[ft.dropdown.Option(p) for p in OPCOES_POSTURA], dense=True)
    dd_distribuicao = ft.Dropdown(label="Prioridade Muscular", value=base_ref.get("foco_distribuicao", OPCOES_DISTRIBUICAO[0]), options=[ft.dropdown.Option(d) for d in OPCOES_DISTRIBUICAO], dense=True)
    tf_obs_meta = ft.TextField(label="Objetivo Final Detalhado", value=base_ref.get("observacoes_meta", EXEMPLO_META), multiline=True, min_lines=2, max_lines=3, dense=True)

    dd_fase = ft.Dropdown(label="N\u00edvel / Fase Inicial", value=base_ref.get("fase", primeira_fase), options=[ft.dropdown.Option(f) for f in FASES_TREINO], dense=True)
    dd_biotipo = ft.Dropdown(label="Bi\u00f3tipo", value=base_ref.get("biotipo", "Mesomorfo"), options=[ft.dropdown.Option(b) for b in BIOTIPOS], dense=True)
    dd_silhueta = ft.Dropdown(label="Formato do Corpo / Silhueta", value=base_ref.get("silhueta", SILHUETAS[0]), options=[ft.dropdown.Option(s) for s in SILHUETAS], dense=True)
    tf_queixa = ft.TextField(
        hint_text="Ex: Nenhuma, Lombar, Joelho ou Ombro",
        value=base_ref.get("queixa", "Nenhuma"),
        content_padding=ft.Padding.symmetric(vertical=14, horizontal=12),
    )

    area_resultado = ft.Column(spacing=12)

    def executar_geracao(semana_alvo: int = 1, reiniciar_ciclo: bool = True):
        semanas_totais = extrair_semanas(dd_prazo.value)
        sem_usar = max(1, min(semana_alvo, semanas_totais))
        plano = gerar_treino_cientifico(
            biotipo=dd_biotipo.value, silhueta=dd_silhueta.value, fase=dd_fase.value,
            queixa=tf_queixa.value, objetivo=dd_objetivo.value, prazo=dd_prazo.value,
            peso_alvo=tf_peso_alvo.value or "56", bf_alvo=tf_bf_alvo.value or "22",
            postura=dd_postura.value, foco_distribuicao=dd_distribuicao.value,
            observacoes_meta=tf_obs_meta.value or "", semana_atual=sem_usar,
        )
        salvar_config("plano_treino_json", json.dumps(plano, ensure_ascii=False))
        salvar_config("meta_peso_kg", tf_peso_alvo.value or "56")
        salvar_config("meta_bf_pct", tf_bf_alvo.value or "22")
        if reiniciar_ciclo:
            iniciar_ciclo(fase=dd_fase.value, queixa=tf_queixa.value, duracao_dias=semanas_totais * 7, total_semanas=semanas_totais, objetivo=dd_objetivo.value)
        renderizar_resultado(plano)
        if on_refresh:
            on_refresh()
        else:
            page.update()

    def acao_avancar_semana(e):
        novo_ciclo = avancar_semana_ciclo()
        executar_geracao(semana_alvo=novo_ciclo["semana_atual"], reiniciar_ciclo=False)
        mostrar_aviso(page, f"Avan\u00e7ou para Semana {novo_ciclo['semana_atual']} de {novo_ciclo['total_semanas']}! Cargas progredidas.")

    def pedir_confirmacao_exclusao(tot_sem: int):
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Excluir Plano de Treino?"),
            content=ft.Text(f"Isso vai remover o plano atual de {tot_sem} semanas e zerar o progresso exibido no Painel. Deseja continuar?"),
        )

        def confirmar(e):
            _fechar_dialogo(page, dlg)
            excluir_ciclo_ativo()
            renderizar_resultado(None)
            mostrar_aviso(page, "Plano de semanas exclu\u00eddo com sucesso!")
            if on_refresh:
                on_refresh()
            else:
                page.update()

        dlg.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: _fechar_dialogo(page, dlg)),
            ft.FilledButton("Sim, Excluir Plano", bgcolor="#DC2626", color=ft.Colors.WHITE, on_click=confirmar),
        ]
        _abrir_dialogo(page, dlg)

    def renderizar_resultado(plano: dict):
        area_resultado.controls.clear()
        if not plano:
            area_resultado.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Text("NENHUM PLANO DE SEMANAS ATIVO", size=13, weight=ft.FontWeight.BOLD, color=COR_VERDE),
                        ft.Text("Configure seu objetivo e dura\u00e7\u00e3o acima e clique em Gerar Plano Completo para criar sua periodiza\u00e7\u00e3o.", size=12, color=cor_sub),
                    ], spacing=6),
                    bgcolor=cor_card, padding=14, border_radius=12, border=ft.Border.all(1, cor_borda),
                )
            )
            return

        c_ativo = obter_ciclo_ativo()
        tot_sem = plano.get("total_semanas", 16)
        sem_at = c_ativo.get("semana_atual", plano.get("semana_atual", 1))
        d_tot = tot_sem * 7
        d_rest = c_ativo.get("dias_restantes", d_tot)
        d_fim = c_ativo.get("data_fim", "--/--")
        prog = c_ativo.get("progresso", sem_at / max(1, tot_sem))

        pode_avancar = sem_at < tot_sem
        card_duracao = ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.CALENDAR_MONTH_ROUNDED, color=COR_VERDE, size=20),
                    ft.Text(f"PLANO DE {tot_sem} SEMANAS ({d_tot} DIAS)", size=13, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True),
                    ft.Container(content=ft.Text(f"Semana {sem_at}/{tot_sem}", size=11, weight=ft.FontWeight.BOLD, color=cor_texto), bgcolor=cor_subcard, padding=6, border_radius=8),
                ]),
                ft.Text(plano.get("bloco_atual", "Bloco 1"), size=14, weight=ft.FontWeight.BOLD, color=cor_texto),
                ft.ProgressBar(value=prog, color=COR_VERDE, bgcolor=cor_subcard, height=8, border_radius=6),
                ft.Text(f"Faltam {d_rest} dias para concluir o ciclo \u2022 T\u00e9rmino previsto: {d_fim}", size=11, color=cor_sub),
                ft.FilledButton(
                    f"Avan\u00e7ar para Semana {sem_at + 1} de {tot_sem} (Progredir Cargas) \u2794" if pode_avancar else "Plano Conclu\u00eddo! Gerar Novo Ciclo",
                    icon=ft.Icons.TRENDING_UP_ROUNDED,
                    bgcolor="#166534" if pode_avancar else COR_DESTAQUE,
                    color=ft.Colors.WHITE,
                    on_click=acao_avancar_semana if pode_avancar else (lambda e: executar_geracao(1, True)),
                    width=500,
                ),
                ft.OutlinedButton(
                    "Excluir Plano Atual",
                    icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                    icon_color="#F87171",
                    on_click=lambda e, ts=tot_sem: pedir_confirmacao_exclusao(ts),
                    width=500,
                ),
            ], spacing=8),
            bgcolor=cor_card, padding=12, border_radius=12, border=ft.Border.all(1.3, COR_VERDE),
        )
        area_resultado.controls.append(card_duracao)

        linhas_est = [ft.Text(f"Estrat\u00e9gia Fisiol\u00f3gica \u2022 Semana {sem_at} de {tot_sem}", size=14, weight=ft.FontWeight.BOLD, color=COR_VERDE)]
        for item in plano.get("estrategia", []):
            linhas_est.append(ft.Text(item, size=12, color=cor_sub))
        area_resultado.controls.append(ft.Container(content=ft.Column(linhas_est, spacing=5), bgcolor=cor_card, padding=12, border_radius=12, border=ft.Border.all(1, cor_borda)))

        blocos_resumo = []
        vistos = set()
        for r in plano.get("roadmap", []):
            if r["bloco"] not in vistos:
                vistos.add(r["bloco"])
                ativo_b = (r["bloco"] in plano.get("bloco_atual", ""))
                blocos_resumo.append(
                    ft.Container(
                        content=ft.Column([
                            ft.Text(f"{r['bloco']} {'(ATIVO)' if ativo_b else ''}", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE if ativo_b else cor_texto),
                            ft.Text(f"{r['titulo']} \u2022 {r['intensidade']}", size=11, color=cor_sub),
                        ], spacing=2),
                        bgcolor=cor_subcard, padding=8, border_radius=8,
                        border=ft.Border.all(1, COR_VERDE if ativo_b else cor_borda),
                    )
                )
        area_resultado.controls.append(ft.Container(content=ft.Column([ft.Text(f"Periodiza\u00e7\u00e3o Completa ({tot_sem} Semanas)", size=14, weight=ft.FontWeight.BOLD, color=COR_VERDE)] + blocos_resumo, spacing=6), bgcolor=cor_card, padding=12, border_radius=12, border=ft.Border.all(1, cor_borda)))

        area_resultado.controls.append(ft.Text(f"Cronograma da Semana {sem_at} de {tot_sem}", size=15, weight=ft.FontWeight.BOLD, color=COR_VERDE))
        area_resultado.controls.append(build_tabela_semanal(plano["cronograma"]))

        area_resultado.controls.append(ft.Text("Detalhamento T\u00e9cnico & Cargas da Semana", size=15, weight=ft.FontWeight.BOLD, color=COR_VERDE))
        for ex in plano.get("detalhes", []):
            area_resultado.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Text(f"{ex['sessao']} \u2022 {ex['papel']} \u2022 {ex['grupo']}", size=11, weight=ft.FontWeight.BOLD, color=COR_VERDE),
                        ft.Text(ex["exercicio"], size=14, weight=ft.FontWeight.BOLD, color=cor_texto),
                        ft.Text(f"Progress\u00e3o: {ex['progressao']}", size=12, color=cor_prog, weight=ft.FontWeight.W_600),
                        ft.Text(f"Cad\u00eancia: {ex['cadencia']} \u2022 {ex['rir']} \u2022 Descanso: {ex['descanso']}", size=11, color=cor_sub),
                        ft.Text(f"Execu\u00e7\u00e3o: {ex['execucao']}", size=11, color=cor_sub),
                        ft.Text(f"Substitutos: {ex['substitutos']}", size=11, italic=True, color=cor_sub),
                    ], spacing=3),
                    bgcolor=cor_card, padding=12, border_radius=10, border=ft.Border.all(1, cor_borda),
                )
            )

    card_objetivo = ft.Container(
        content=ft.Column([
            ft.Text("1. Objetivo Final a Ser Alcan\u00e7ado", size=15, weight=ft.FontWeight.BOLD, color=COR_VERDE),
            dd_objetivo, ft.Row([tf_peso_alvo, tf_bf_alvo], spacing=8), dd_prazo, dd_postura, dd_distribuicao, tf_obs_meta,
        ], spacing=8),
        bgcolor=cor_card, padding=12, border_radius=12, border=ft.Border.all(1, cor_borda),
    )

    form_card = ft.Container(
        content=ft.Column([
            ft.Text("2. Prescri\u00e7\u00e3o Cient\u00edfica Personalizada", size=15, weight=ft.FontWeight.BOLD, color=COR_VERDE),
            dd_fase, dd_biotipo, dd_silhueta,
            ft.Text("Limitações Articulares (Nenhuma, Lombar, Joelho, Ombro)", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE),
            tf_queixa,
            ft.FilledButton(
                "Gerar Plano Completo (Semanas Progressivas)",
                icon=ft.Icons.AUTO_AWESOME_ROUNDED,
                bgcolor=COR_DESTAQUE, color=ft.Colors.WHITE,
                on_click=lambda e: (executar_geracao(1, True), mostrar_aviso(page, "Plano gerado e sincronizado com o Painel!")),
                width=500,
            ),
        ], spacing=8),
        bgcolor=cor_card, padding=12, border_radius=12, border=ft.Border.all(1, cor_borda),
    )

    renderizar_resultado(plano_inicial)
    return ft.Column([card_objetivo, form_card, area_resultado], spacing=12)


def build_sugestao_panel(page: ft.Page, on_refresh=None, *args, **kwargs) -> ft.Column:
    return build_view(page, on_refresh if callable(on_refresh) else None)
