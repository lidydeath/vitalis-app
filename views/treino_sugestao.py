from core.settings_manager import obter_config
import flet as ft
from core.workout_cycles import FASES_TREINO, obter_ciclo_ativo, proxima_fase, salvar_ciclo
from core.workout_generator import CATALOGO, QUEIXAS, SILHUETAS, SOMATOTIPOS, gerar_sugestao_treino
from database.crud import adicionar_exercicio, listar_medidas
from views.treino_ciclo_ui import build_card_ciclo, build_tabela_semanal
from views.ui_components import COR_CARD, COR_PRIMARIA, mostrar_aviso, secao_titulo

ESTADO = {"resultado": None}


def build_sugestao_panel(page: ft.Page, on_refresh) -> ft.Column:
    medidas = listar_medidas()
    peso_atual = float(medidas[-1]["peso_kg"]) if medidas else 56.0
    grupos = list(CATALOGO.keys())
    ciclo = obter_ciclo_ativo()

    if ciclo and ciclo["expirado"]:
        mostrar_aviso(page, f"Notificação: seu treino ({ciclo['fase']}) expirou! Passe para o próximo nível.")

    dd_fase = ft.Dropdown(
        label="Nível / Fase do Treino",
        value=ciclo["fase"] if ciclo else list(FASES_TREINO.keys())[0],
        options=[ft.dropdown.Option(k) for k in FASES_TREINO],
        dense=True,
    )
    dd_sil = ft.Dropdown(label="Formato Corporal (Silhueta)", value=ciclo["silhueta"] if ciclo else list(SILHUETAS.keys())[0], options=[ft.dropdown.Option(k) for k in SILHUETAS], dense=True)
    dd_som = ft.Dropdown(label="Biótipo (Somatotipo)", value=ciclo["somatotipo"] if ciclo else "Mesomorfo", options=[ft.dropdown.Option(k) for k in SOMATOTIPOS], dense=True)
    dd_queixa = ft.Dropdown(label="Parte a Melhorar (Queixa)", value=ciclo["queixa"] if ciclo else QUEIXAS[0], options=[ft.dropdown.Option(q) for q in QUEIXAS], dense=True)
    dd_prio = ft.Dropdown(label="Grupo Prioritário (MAV)", value=ciclo["prioritario"] if ciclo else "Glúteos", options=[ft.dropdown.Option(g) for g in grupos], dense=True)
    dd_prim = ft.Dropdown(label="Grupo Primário", value=ciclo["primario"] if ciclo else "Posteriores e Coxas", options=[ft.dropdown.Option(g) for g in grupos], dense=True, expand=True)
    dd_sec = ft.Dropdown(label="Grupo Secundário (MEV)", value=ciclo["secundario"] if ciclo else "Ombros (Deltoides)", options=[ft.dropdown.Option(g) for g in grupos], dense=True, expand=True)
    area_res = ft.Column(spacing=10)

    def salvar_tudo(e):
        res = ESTADO.get("resultado")
        if not res:
            return
        salvar_ciclo(res["fase"], dd_sil.value, dd_som.value, dd_queixa.value, dd_prio.value, dd_prim.value, dd_sec.value)
        total = 0
        for bloco_dia in res["cronograma"]:
            for ex in bloco_dia["itens"]:
                adicionar_exercicio({
                    "dia_treino": f"{bloco_dia['dia']} • {bloco_dia['foco']}",
                    "grupo_muscular": ex["grupo_muscular"],
                    "exercicio": f"{ex['exercicio']} ({ex['cadencia']} | {ex['rir']})",
                    "series": ex["series"],
                    "repeticoes": ex["repeticoes"],
                    "carga_kg": ex["carga_kg"],
                })
                total += 1
        mostrar_aviso(page, f"Ciclo iniciado ({res['semanas']} sem.) e {total} exercícios salvos na ficha!")
        on_refresh()

    def avancar_fase(nova_fase: str):
        dd_fase.value = nova_fase
        gerar_clique(None)

    def gerar_clique(e):
        res = gerar_sugestao_treino(dd_sil.value, dd_som.value, dd_queixa.value, dd_prio.value, dd_prim.value, dd_sec.value, peso_atual, dd_fase.value)
        ESTADO["resultado"] = res
        prox = proxima_fase(res["fase"])
        dd_prox_preview = ft.Dropdown(label="Próximo Treino (Mais Avançado)", value=prox, options=[ft.dropdown.Option(k) for k in FASES_TREINO], dense=True)
        area_res.controls.clear()
        area_res.controls.append(ft.Container(
            content=ft.Column([
                ft.Text(f"Estratégia Científica • {res['fase']}", weight=ft.FontWeight.BOLD, size=14, color="#4ADE80"),
                ft.Text(f"• Duração do Treino: {res['tempo_sessao']} por sessão | Ciclo: {res['semanas']} semanas", size=12, weight=ft.FontWeight.BOLD),
                ft.Text(f"• Silhueta: {res['estrategia_silhueta']}", size=12),
                ft.Text(f"• Biótipo: {res['metodo_somatotipo']}", size=12),
                ft.Text(f"• Técnica & Descanso: {res['tecnica_fase']} | Descanso: {res['descanso_padrao']}", size=12),
            ], spacing=4),
            bgcolor="#1E222A" if obter_config("tema", "dark") == "dark" else "#E0F2F1", padding=12, border_radius=10, border=ft.Border.all(1, ft.Colors.TEAL_200),
        ))
        area_res.controls.append(secao_titulo("Cronograma Semanal Gerado"))
        area_res.controls.append(build_tabela_semanal(res["cronograma"]))
        area_res.controls.append(secao_titulo("Detalhamento Técnico & Progressão de Cargas"))
        for ex in res["exercicios"]:
            area_res.controls.append(ft.Container(
                content=ft.Column([
                    ft.Text(f"{ex['prioridade']} • {ex['grupo_muscular']}", size=11, color="#4ADE80", weight=ft.FontWeight.BOLD),
                    ft.Text(ex["exercicio"], size=14, weight=ft.FontWeight.BOLD),
                    ft.Text(f"Progressão: {ex['progressao']}", size=12, weight=ft.FontWeight.W_600, color="#80CBC4" if obter_config("tema", "dark") == "dark" else ft.Colors.BLUE_GREY_900),
                    ft.Text(f"Cadência: {ex['cadencia']} • {ex['rir']} • Descanso: {ex['descanso']}", size=11, color="#E2E8F0" if obter_config("tema", "dark") == "dark" else ft.Colors.GREY_800),
                    ft.Text(f"Execução: {ex['bio']}", size=11, color="#F8FAFC" if obter_config("tema", "dark") == "dark" else ft.Colors.GREY_900),
                    ft.Text(f"Substitutos: {ex['subs']}", size=11, italic=True, color="#CBD5E1" if obter_config("tema", "dark") == "dark" else ft.Colors.GREY_700),
                ], spacing=3),
                bgcolor=COR_CARD, padding=12, border_radius=10, border=ft.Border.all(1, ft.Colors.GREY_200),
            ))
        area_res.controls.append(ft.Container(
            content=ft.Column([
                ft.Text("Evolução de Ciclo", weight=ft.FontWeight.BOLD, size=13, color="#4ADE80"),
                dd_prox_preview,
                ft.OutlinedButton("Simular Próximo Treino Avançado", icon=ft.Icons.TRENDING_UP_ROUNDED, on_click=lambda ev: avancar_fase(dd_prox_preview.value), width=400),
                ft.FilledButton("Salvar Treino & Iniciar Ciclo", icon=ft.Icons.SAVE_ALT, on_click=salvar_tudo, bgcolor="#4ADE80", width=400),
            ], spacing=8),
            bgcolor=COR_CARD, padding=12, border_radius=10, border=ft.Border.all(1, ft.Colors.GREY_300),
        ))
        page.update()

    return ft.Column([
        build_card_ciclo(ciclo, avancar_fase),
        ft.Container(
            content=ft.Column([
                secao_titulo("Prescrição Científica Personalizada"),
                dd_fase, dd_sil, dd_som, dd_queixa, dd_prio,
                ft.Row([dd_prim, dd_sec], spacing=8),
                ft.FilledButton("Gerar Treino Científico", icon=ft.Icons.AUTO_AWESOME, on_click=gerar_clique, bgcolor="#4ADE80", width=400),
            ], spacing=8),
            bgcolor=COR_CARD, padding=12, border_radius=12, border=ft.Border.all(1, ft.Colors.GREY_200),
        ),
        area_res,
    ], spacing=12)
