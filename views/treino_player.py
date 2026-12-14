import re
import threading
import time
import flet as ft
from core.dashboard_manager import salvar_progresso_player_hoje
from core.settings_manager import obter_config
from views.exercicio_desenho import criar_visual_exercicio
from views.ui_components import mostrar_aviso

COR_VERDE = "#4ADE80"
COR_DESTAQUE = "#E85D3F"


def _segundos_descanso(texto: str) -> int:
    nums = [int(x) for x in re.findall(r"\d+", texto or "")]
    return nums[-1] if nums else 90


def _dividir_series(ex: dict) -> list:
    prog = ex.get("progressao", "")
    if "\u2192" in prog:
        partes = [p.strip() for p in prog.split("\u2192") if p.strip()]
        if partes:
            return partes
    total = max(1, int(ex.get("series", 3)))
    reps = ex.get("reps", 12)
    carga = ex.get("carga_kg", 0)
    sufixo = f"{carga}kg" if carga else "peso corporal"
    return [f"S{i + 1}: {reps}x ({sufixo})" for i in range(total)]


def _normalizar_queixa(q: str) -> str:
    ql = (q or "").lower()
    if "lombar" in ql:
        return "Lombar"
    if "joelho" in ql:
        return "Joelho"
    if "ombro" in ql:
        return "Ombro"
    return "Nenhuma"


def build_trainer_view(page: ft.Page, sessao_hoje: dict, on_voltar, on_concluir_dia) -> ft.Column:
    escuro = obter_config("tema", "dark") == "dark"
    pal = {
        "card": "#1E222A" if escuro else ft.Colors.WHITE,
        "subcard": "#262B35" if escuro else ft.Colors.GREY_100,
        "borda": "#323846" if escuro else ft.Colors.GREY_300,
        "texto": "#F8FAFC" if escuro else ft.Colors.GREY_900,
        "sub": "#CBD5E1" if escuro else ft.Colors.GREY_700,
    }

    exercicios = sessao_hoje.get("exercicios", [])
    titulo_dia = sessao_hoje.get("titulo", "Treino de Hoje")
    descricao_dia = sessao_hoje.get("descricao", "")
    semana_num = sessao_hoje.get("semana", 1)
    total_semanas = sessao_hoje.get("total_semanas", 16)
    bloco_num = ((max(1, int(semana_num)) - 1) // 4) + 1
    prog_salvo = sessao_hoje.get("progresso_player", {})

    if not exercicios:
        etapas = [
            ("1. Aquecimento & Mobilidade Articular (8 min)", "Libera\u00e7\u00e3o tor\u00e1cica, mobilidade de quadril e ativa\u00e7\u00e3o de gl\u00fateo m\u00e9dio."),
            (f"2. Bloco Principal: {titulo_dia}", descricao_dia or "Mantenha ritmo constante, postura alinhada e respira\u00e7\u00e3o controlada."),
            ("3. Desacelera\u00e7\u00e3o & Alongamento Cadeia Anterior (5 min)", "Alongamento de peitoral e flexores do quadril para alinhamento postural."),
        ]
        checks = [ft.Checkbox(label=t, value=False) for t, _ in etapas]
        return ft.Column([
            ft.Row([
                ft.IconButton(ft.Icons.ARROW_BACK_ROUNDED, on_click=lambda e: on_voltar()),
                ft.Text(f"TREINADOR GUIADO \u2022 SEMANA {semana_num}/{total_semanas}", size=13, weight=ft.FontWeight.BOLD, color=COR_DESTAQUE, expand=True),
            ]),
            *[ft.Container(content=ft.Column([checks[i], ft.Text(desc, size=12, color=pal["sub"])], spacing=4), bgcolor=pal["card"], padding=12, border_radius=12, border=ft.Border.all(1, pal["borda"])) for i, (_, desc) in enumerate(etapas)],
            ft.FilledButton("CONCLUIR SESS\u00c3O DE HOJE \u2713", icon=ft.Icons.CHECK_CIRCLE_ROUNDED, bgcolor="#166534", color=ft.Colors.WHITE, on_click=lambda e: on_concluir_dia(), width=500),
        ], spacing=10)

    series_iniciais = {i: set() for i in range(len(exercicios))}
    for k_str, vals in (prog_salvo.get("series_feitas") or {}).items():
        if k_str.isdigit() and int(k_str) in series_iniciais:
            series_iniciais[int(k_str)] = set(vals)

    estado = {
        "idx": prog_salvo.get("idx", 0),
        "series_feitas": series_iniciais,
        "concluidos": set(prog_salvo.get("concluidos", [])),
        "rest_sec": 90,
        "rest_max": 90,
        "timer_id": 0,
        "limitacao": _normalizar_queixa(sessao_hoje.get("queixa", "Nenhuma")),
    }

    def persistir_estado():
        salvar_progresso_player_hoje(estado["idx"], list(estado["concluidos"]), estado["series_feitas"])

    conteudo_dinamico = ft.Column(spacing=10)
    txt_ring = ft.Text("90s", size=17, weight=ft.FontWeight.BOLD, color=pal["texto"])
    ring_timer = ft.ProgressRing(value=1.0, width=86, height=86, stroke_width=6, color=COR_DESTAQUE, bgcolor=pal["subcard"])

    def iniciar_descanso(segundos: int):
        estado["timer_id"] += 1
        tid = estado["timer_id"]
        estado["rest_sec"] = max(0, segundos)
        estado["rest_max"] = max(1, segundos)
        txt_ring.value = f"{estado['rest_sec']}s" if estado["rest_sec"] > 0 else "OK!"
        ring_timer.value = 1.0 if estado["rest_sec"] > 0 else 0.0
        try:
            txt_ring.update()
            ring_timer.update()
        except Exception:
            pass

        def rodar():
            while estado["timer_id"] == tid and estado["rest_sec"] > 0:
                time.sleep(1)
                if estado["timer_id"] != tid:
                    return
                estado["rest_sec"] -= 1
                txt_ring.value = f"{estado['rest_sec']}s" if estado["rest_sec"] > 0 else "OK!"
                ring_timer.value = estado["rest_sec"] / estado["rest_max"]
                try:
                    txt_ring.update()
                    ring_timer.update()
                except Exception:
                    return

        threading.Thread(target=rodar, daemon=True).start()

    def renderizar():
        conteudo_dinamico.controls.clear()
        idx = estado["idx"]
        total = len(exercicios)
        ex = exercicios[idx]
        series_lista = _dividir_series(ex)
        feitas = estado["series_feitas"][idx]
        seg_padrao = _segundos_descanso(ex.get("descanso", "90s"))

        if estado["timer_id"] == 0:
            txt_ring.value = f"{seg_padrao}s"
            ring_timer.value = 1.0

        sessao_curta = titulo_dia.split("\u2022")[0].strip()
        prog_barra = max((idx + 1) / max(1, total), len(estado["concluidos"]) / max(1, total))

        header_prog = ft.Column([
            ft.Text(f"{sessao_curta} \u2022 Semana {semana_num} de {total_semanas} \u2022 Bloco {bloco_num}", size=12, color=pal["sub"], weight=ft.FontWeight.W_600),
            ft.ProgressBar(value=prog_barra, color=COR_DESTAQUE, bgcolor=pal["subcard"], height=6, border_radius=6),
        ], spacing=6)
        conteudo_dinamico.controls.append(header_prog)

        card_titulo = ft.Container(
            content=ft.Column([
                ft.Text(f"EXERC\u00cdCIO {idx + 1} DE {total}: {ex['exercicio'].upper()}", size=14, weight=ft.FontWeight.BOLD, color=pal["texto"]),
                ft.Text(f"Foco: {ex.get('grupo', '')} \u2022 {ex.get('papel', '')}", size=12, color=pal["sub"]),
            ], spacing=3),
            bgcolor=pal["card"], padding=12, border_radius=12, border=ft.Border.all(1, pal["borda"]),
        )
        conteudo_dinamico.controls.append(card_titulo)

        conteudo_dinamico.controls.append(criar_visual_exercicio(ex["exercicio"], escuro))

        linhas_series = [ft.Text("S\u00c9RIES & PROGRESS\u00c3O DE CARGAS", size=12, weight=ft.FontWeight.BOLD, color=pal["texto"])]
        for s_idx, s_txt in enumerate(series_lista):
            ok = s_idx in feitas

            def toggle_serie(e, si=s_idx):
                if si in estado["series_feitas"][idx]:
                    estado["series_feitas"][idx].remove(si)
                else:
                    estado["series_feitas"][idx].add(si)
                    iniciar_descanso(seg_padrao)
                persistir_estado()
                renderizar()
                page.update()

            badge_txt = "[\u2713 Feito]" if ok else "[ ] Iniciar"
            linhas_series.append(
                ft.Container(
                    content=ft.Row([
                        ft.Text(s_txt, size=12, color=pal["texto"], expand=True),
                        ft.Text(badge_txt, size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE if ok else pal["sub"]),
                    ], spacing=4),
                    padding=ft.Padding.symmetric(vertical=4, horizontal=6),
                    border_radius=6,
                    bgcolor="#162922" if ok else "transparent",
                    on_click=toggle_serie,
                )
            )

        painel_ring = ft.Container(
            content=ft.Column([
                ft.Stack(
                    [
                        ring_timer,
                        ft.Container(
                            content=ft.Column(
                                [
                                    ft.Text("Descanso:", size=10, color=pal["sub"], text_align=ft.TextAlign.CENTER),
                                    txt_ring,
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=1,
                                tight=True,
                            ),
                            width=86, height=86, alignment=ft.Alignment(0, 0),
                        ),
                    ],
                    width=86, height=86,
                ),
                ft.Row([
                    ft.OutlinedButton("+15s", on_click=lambda e: iniciar_descanso(estado["rest_sec"] + 15), style=ft.ButtonStyle(padding=6)),
                    ft.OutlinedButton("Pular", on_click=lambda e: iniciar_descanso(0), style=ft.ButtonStyle(padding=6)),
                ], spacing=4, alignment=ft.MainAxisAlignment.CENTER),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6),
            bgcolor=pal["subcard"], padding=10, border_radius=12, border=ft.Border.all(1, pal["borda"]),
        )

        card_series_timer = ft.Container(
            content=ft.Row([
                ft.Column(linhas_series, spacing=4, expand=True),
                painel_ring,
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            bgcolor=pal["card"], padding=12, border_radius=12, border=ft.Border.all(1, pal["borda"]),
        )
        conteudo_dinamico.controls.append(card_series_timer)

        opcoes_lim = ["Nenhuma", "Lombar", "Joelho", "Ombro"]
        chips_lim = []
        for op in opcoes_lim:
            sel = (estado["limitacao"] == op)
            chips_lim.append(
                ft.Container(
                    content=ft.Text(op, size=11, weight=ft.FontWeight.BOLD, color="#0F172A" if sel else pal["texto"]),
                    bgcolor=COR_VERDE if sel else pal["subcard"],
                    padding=ft.Padding.symmetric(vertical=6, horizontal=10),
                    border_radius=8,
                    border=ft.Border.all(1, COR_VERDE if sel else pal["borda"]),
                    on_click=lambda e, v=op: (estado.update({"limitacao": v}), renderizar(), page.update()),
                )
            )

        sem_rest = (estado["limitacao"] == "Nenhuma")
        msg_status = "\u2713 Sem Restri\u00e7\u00f5es \u2022 Carga Recomendada: 100%" if sem_rest else f"\u26a0 Prote\u00e7\u00e3o {estado['limitacao']} \u2022 Substituto: {ex.get('substitutos', '')}"
        card_lim = ft.Container(
            content=ft.Column([
                ft.Text("Limita\u00e7\u00f5es Articulares", size=12, weight=ft.FontWeight.BOLD, color=pal["sub"]),
                ft.Row(chips_lim, spacing=6, wrap=True),
                ft.Container(
                    content=ft.Text(msg_status, size=11, weight=ft.FontWeight.BOLD, color=COR_VERDE if sem_rest else "#FBBF24"),
                    bgcolor="#162922" if sem_rest else "#2D2312",
                    padding=ft.Padding.symmetric(vertical=6, horizontal=10),
                    border_radius=8,
                ),
                ft.Text(f"Execu\u00e7\u00e3o: {ex.get('execucao', '')}", size=11, color=pal["sub"]),
            ], spacing=8),
            bgcolor=pal["card"], padding=12, border_radius=12, border=ft.Border.all(1, pal["borda"]),
        )
        conteudo_dinamico.controls.append(card_lim)

        ultimo = (idx == total - 1)

        def avancar_ex(e):
            estado["concluidos"].add(idx)
            estado["timer_id"] += 1
            if not ultimo:
                estado["idx"] += 1
                estado["timer_id"] = 0
                persistir_estado()
                renderizar()
                mostrar_aviso(page, f"Exerc\u00edcio {idx + 1}/{total} conclu\u00eddo!")
                page.update()
            else:
                persistir_estado()
                on_concluir_dia()

        btn_avancar = ft.FilledButton(
            "FINALIZAR TREINO COMPLETO \u2713" if ultimo else f"CONCLUIR EXERC\u00cdCIO & AVAN\u00c7AR ({idx + 1}/{total}) \u2192",
            bgcolor="#166534" if ultimo else COR_DESTAQUE,
            color=ft.Colors.WHITE,
            height=48,
            on_click=avancar_ex,
            width=500,
        )
        conteudo_dinamico.controls.append(btn_avancar)

    renderizar()
    return ft.Column(
        [
            ft.Row([
                ft.IconButton(ft.Icons.ARROW_BACK_ROUNDED, tooltip="Voltar ao Painel", on_click=lambda e: (estado.update({"timer_id": estado["timer_id"] + 1}), persistir_estado(), on_voltar())),
                ft.Column([
                    ft.Text("VALKYRIE HEALTH", size=15, weight=ft.FontWeight.BOLD, color=COR_DESTAQUE),
                    ft.Text(f"TREINADOR GUIADO \u2022 SEMANA {semana_num}/{total_semanas}", size=11, color=pal["sub"]),
                ], spacing=0, expand=True),
            ]),
            conteudo_dinamico,
        ],
        spacing=8,
    )
