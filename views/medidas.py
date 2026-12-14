import flet as ft
from core.body_diagnostics import (
    BIOTIPOS_LISTA,
    SEXOS_LISTA,
    excluir_avaliacao_por_id,
    excluir_todas_avaliacoes,
    excluir_ultima_avaliacao,
    gerar_diagnostico_fisico,
    obter_historico_avaliacoes,
    obter_ultima_avaliacao,
    registrar_avaliacao,
)
from core.settings_manager import obter_config
from views.ui_components import mostrar_aviso

COR_VERDE = "#4ADE80"
COR_DESTAQUE = "#E85D3F"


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



import sqlite3 as _sq_hist

def _carregar_historico_medidas():
    try:
        con = _sq_hist.connect("vitalis.db")
        con.row_factory = _sq_hist.Row
        rows = con.execute("SELECT * FROM medidas_corporais ORDER BY id DESC LIMIT 30").fetchall()
        con.close()
        return [dict(r) for r in rows]
    except Exception:
        return []

def _excluir_registro_medida(reg_id: int):
    try:
        con = _sq_hist.connect("vitalis.db")
        con.execute("DELETE FROM medidas_corporais WHERE id = ?", (reg_id,))
        con.commit()
        con.close()
    except Exception:
        pass

def _comparar_registros(atual: dict, anterior: dict) -> list:
    if not anterior:
        return []
    campos = [
        ("peso_kg", "Peso", "kg", True),
        ("bf_pct", "% Gordura", "%", True),
        ("cintura_cm", "Cintura", "cm", True),
        ("abdomen_cm", "Abdômen", "cm", True),
        ("quadril_cm", "Quadril", "cm", False),
        ("ombros_cm", "Ombros", "cm", False),
        ("torax_cm", "Tórax", "cm", False),
        ("coxa_cm", "Coxa", "cm", False),
        ("panturrilha_cm", "Panturrilha", "cm", False),
        ("braco_cm", "Braço", "cm", False),
    ]
    res = []
    for col, nome, un, menor_melhor in campos:
        v1 = atual.get(col)
        v2 = anterior.get(col)
        if v1 is not None and v2 is not None:
            try:
                v1, v2 = float(v1), float(v2)
                if v1 <= 0 or v2 <= 0:
                    continue
                diff = round(v1 - v2, 1)
                if diff == 0:
                    continue
                melhorou = (diff < 0) if menor_melhor else (diff > 0)
                sinal = "+" if diff > 0 else ""
                seta = "▼" if diff < 0 else "▲"
                status = "Melhoria" if melhorou else "Piora"
                res.append((nome, f"{v2:.1f}{un} → {v1:.1f}{un}", f"{seta} {sinal}{diff:.1f}{un} ({status})", melhorou))
            except Exception:
                pass
    return ft.SafeArea(
        content=res,
        expand=True,
    )

def _abrir_modal_historico(page, on_refresh=None):
    lista_col = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, height=400, width=360)

    def _fechar(e=None):
        dlg.open = False
        if hasattr(page, "close"):
            try:
                page.close(dlg)
            except Exception:
                pass
        page.update()

    def _montar_lista():
        lista_col.controls.clear()
        regs = _carregar_historico_medidas()
        if not regs:
            lista_col.controls.append(
                ft.Text("Nenhuma medida registrada no histórico ainda.", size=12, color="#94A3B8")
            )
            return

        for idx, reg in enumerate(regs):
            ant = regs[idx + 1] if idx + 1 < len(regs) else None
            diffs = _comparar_registros(reg, ant)
            data_str = str(reg.get("data_registro") or reg.get("data") or f"Registro #{reg.get('id')}")

            valores = []
            for col, rot, un in [
                ("peso_kg", "Peso", "kg"),
                ("bf_pct", "BF", "%"),
                ("cintura_cm", "Cintura", "cm"),
                ("quadril_cm", "Quadril", "cm"),
                ("ombros_cm", "Ombros", "cm"),
                ("torax_cm", "Tórax", "cm"),
                ("coxa_cm", "Coxa", "cm"),
                ("panturrilha_cm", "Panturrilha", "cm"),
                ("braco_cm", "Braço", "cm"),
            ]:
                val = reg.get(col)
                if val is not None and float(val) > 0:
                    valores.append(f"{rot}: {float(val):.1f}{un}")

            badges = []
            for nome, comp_txt, delta_txt, melhorou in diffs:
                cor_b = "#4ADE80" if melhorou else "#F87171"
                badges.append(
                    ft.Container(
                        content=ft.Text(f"{nome}: {delta_txt}", size=9.5, weight=ft.FontWeight.BOLD, color=cor_b),
                        padding=ft.Padding.symmetric(horizontal=6, vertical=2),
                        border_radius=6,
                        border=ft.Border.all(0.8, cor_b),
                    )
                )

            def _del(ev, rid=reg["id"]):
                _excluir_registro_medida(rid)
                _montar_lista()
                page.update()
                if on_refresh:
                    on_refresh()

            bloco = [
                ft.Row(
                    [
                        ft.Text(
                            data_str + (" (Atual)" if idx == 0 else ""),
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color="#FF5F1F" if idx == 0 else "#F8FAFC",
                            expand=True,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                            icon_color="#F87171",
                            icon_size=18,
                            tooltip="Excluir este registro",
                            on_click=_del,
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Text(" • ".join(valores) if valores else "Sem medidas", size=11, color="#CBD5E1"),
            ]
            if badges:
                bloco.append(ft.Row(badges, wrap=True, spacing=5, run_spacing=5))
            elif ant is None:
                bloco.append(ft.Text("Base inicial (registre a próxima para comparar)", size=10, color="#64748B"))

            lista_col.controls.append(
                ft.Container(
                    content=ft.Column(bloco, spacing=4),
                    bgcolor="#1E2530",
                    padding=10,
                    border_radius=10,
                    border=ft.Border.all(1, "#FF5F1F" if idx == 0 else "#303846"),
                )
            )

    _montar_lista()
    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Row(
            [
                ft.Icon(ft.Icons.HISTORY_ROUNDED, color="#4ADE80", size=22),
                ft.Text("Histórico & Comparação", size=15, weight=ft.FontWeight.BOLD, expand=True),
            ]
        ),
        content=lista_col,
        actions=[
            ft.TextButton("Fechar", on_click=_fechar),
        ],
    )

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


def build_view(page: ft.Page, on_refresh=None) -> ft.Column:
    escuro = obter_config("tema", "dark") == "dark"
    pal = {
        "card": "#1E222A" if escuro else ft.Colors.WHITE,
        "subcard": "#262B35" if escuro else ft.Colors.GREY_100,
        "borda": "#323846" if escuro else ft.Colors.GREY_300,
        "texto": "#F8FAFC" if escuro else ft.Colors.GREY_900,
        "sub": "#CBD5E1" if escuro else ft.Colors.GREY_700,
    }

    ult = obter_ultima_avaliacao()

    def _fmt(v) -> str:
        return "" if not v or float(v) == 0 else str(v)

    tf_altura = ft.TextField(label="Altura (cm)", value=_fmt(ult.get("altura", 162)), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    tf_idade = ft.TextField(label="Idade (anos)", value=_fmt(ult.get("idade", 30)), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    dd_sexo = ft.Dropdown(
        label="Sexo",
        value=ult.get("sexo") if ult.get("sexo") in SEXOS_LISTA else "Feminino",
        options=[ft.dropdown.Option(s) for s in SEXOS_LISTA],
        dense=True,
        expand=True,
    )
    dd_biotipo = ft.Dropdown(
        label="Bi\u00f3tipo Predominante",
        value=ult.get("biotipo") if ult.get("biotipo") in BIOTIPOS_LISTA else BIOTIPOS_LISTA[0],
        options=[ft.dropdown.Option(b) for b in BIOTIPOS_LISTA],
        dense=True,
        expand=True,
    )

    tf_peso = ft.TextField(label="Peso Atual (kg)", value=_fmt(ult.get("peso")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    tf_bf = ft.TextField(label="% Gordura (opcional)", value=_fmt(ult.get("gordura")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)

    tf_cintura = ft.TextField(label="Cintura (cm)", value=_fmt(ult.get("cintura")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    tf_quadril = ft.TextField(label="Quadril (cm)", value=_fmt(ult.get("quadril")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    tf_ombros = ft.TextField(label="Ombros (cm)", value=_fmt(ult.get("ombros")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    tf_torax = ft.TextField(label="T\u00f3rax (cm)", value=_fmt(ult.get("torax")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    tf_coxa = ft.TextField(label="Coxa (cm)", value=_fmt(ult.get("coxa")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    tf_pant = ft.TextField(label="Panturrilha (cm)", value=_fmt(ult.get("panturrilha")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    tf_braco = ft.TextField(label="Bra\u00e7o (cm)", value=_fmt(ult.get("braco")), keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)

    area_diagnostico = ft.Column(spacing=10)

    def _sincronizar_campos(av: dict):
        tf_peso.value = _fmt(av.get("peso"))
        tf_bf.value = _fmt(av.get("gordura"))
        tf_cintura.value = _fmt(av.get("cintura"))
        tf_quadril.value = _fmt(av.get("quadril"))
        tf_ombros.value = _fmt(av.get("ombros"))
        tf_torax.value = _fmt(av.get("torax"))
        tf_coxa.value = _fmt(av.get("coxa"))
        tf_pant.value = _fmt(av.get("panturrilha"))
        tf_braco.value = _fmt(av.get("braco"))

    def _notificar_atualizacao():
        if on_refresh:
            on_refresh()
        else:
            page.update()

    def card(conteudo: ft.Control, borda: str = None) -> ft.Container:
        return ft.Container(
            content=conteudo, bgcolor=pal["card"], padding=13, border_radius=12,
            border=ft.Border.all(1.2 if borda else 1, borda or pal["borda"]),
        )

    def confirmar_exclusao_item(row_id: int, data_reg: str):
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Excluir Registro?"),
            content=ft.Text(f"Remover a avalia\u00e7\u00e3o do dia {data_reg}? O diagn\u00f3stico e o Painel ser\u00e3o recalculados automaticamente."),
        )

        def executar(e):
            _fechar_dialogo(page, dlg)
            novo_ult = excluir_avaliacao_por_id(row_id)
            _sincronizar_campos(novo_ult)
            renderizar_diagnostico()
            mostrar_aviso(page, "Registro exclu\u00eddo e diagn\u00f3stico recalculado!")
            _notificar_atualizacao()

        dlg.actions = [
            ft.TextButton("Cancelar", on_click=lambda e: _fechar_dialogo(page, dlg)),
            ft.FilledButton("Excluir", bgcolor="#DC2626", color=ft.Colors.WHITE, on_click=executar),
        ]
        _abrir_dialogo(page, dlg)

    def abrir_gerenciador_exclusao(e):
        hist = obter_historico_avaliacoes(limite=50)
        if not hist:
            mostrar_aviso(page, "Nenhuma medida salva para excluir no momento.")
            return

        ultimo_reg = hist[0]
        qtd_total = len(hist)
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Excluir Medidas"),
            content=ft.Text(
                f"Escolha como deseja limpar seus dados ({qtd_total} registro(s) salvo(s)):\n\n"
                f"\u2022 Desfazer \u00daltimo: remove apenas {ultimo_reg.get('data', '--')} ({ultimo_reg.get('peso', '--')} kg) e volta para a medi\u00e7\u00e3o anterior.\n"
                "\u2022 Limpar Tudo: apaga o hist\u00f3rico de medidas, mantendo sua Altura, Idade, Sexo e Bi\u00f3tipo."
            ),
        )

        def acao_desfazer_ultimo(ev):
            _fechar_dialogo(page, dlg)
            novo_ult = excluir_ultima_avaliacao()
            _sincronizar_campos(novo_ult)
            renderizar_diagnostico()
            mostrar_aviso(page, "\u00daltima medi\u00e7\u00e3o removida! Diagn\u00f3stico restaurado.")
            _notificar_atualizacao()

        def acao_limpar_tudo(ev):
            _fechar_dialogo(page, dlg)
            novo_ult = excluir_todas_avaliacoes()
            _sincronizar_campos(novo_ult)
            renderizar_diagnostico()
            mostrar_aviso(page, "Hist\u00f3rico de medidas limpo (perfil estrutural mantido).")
            _notificar_atualizacao()

        dlg.actions = [
            ft.TextButton("Cancelar", on_click=lambda ev: _fechar_dialogo(page, dlg)),
            ft.OutlinedButton("Desfazer \u00daltimo", icon=ft.Icons.UNDO_ROUNDED, on_click=acao_desfazer_ultimo),
            ft.FilledButton("Limpar Tudo", icon=ft.Icons.DELETE_FOREVER_ROUNDED, bgcolor="#DC2626", color=ft.Colors.WHITE, on_click=acao_limpar_tudo),
        ]
        _abrir_dialogo(page, dlg)

    def renderizar_diagnostico():
        area_diagnostico.controls.clear()
        atual = obter_ultima_avaliacao()
        diag = gerar_diagnostico_fisico(atual)

        if not diag.get("pronto"):
            area_diagnostico.controls.append(
                card(ft.Column([
                    ft.Text("DIAGN\u00d3STICO DE SA\u00daDE & PERFORMANCE", size=13, weight=ft.FontWeight.BOLD, color=COR_VERDE),
                    ft.Text("Preencha sua altura, peso e medidas acima e toque em Salvar Medidas & Gerar Diagn\u00f3stico para analisar sua composi\u00e7\u00e3o corporal, risco metab\u00f3lico e simetria.", size=12, color=pal["sub"]),
                ], spacing=6))
            )
            return

        box_imc = ft.Container(
            content=ft.Column([
                ft.Text("IMC / TMB Basal", size=10, color=pal["sub"]),
                ft.Text(f"{diag['imc']} \u2022 {diag['tmb']} kcal", size=13, weight=ft.FontWeight.BOLD, color=pal["texto"]),
            ], spacing=2),
            bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True,
        )
        box_massa = ft.Container(
            content=ft.Column([
                ft.Text("Massa Magra / Gorda", size=10, color=pal["sub"]),
                ft.Text(
                    f"{diag['massa_magra']}kg / {diag['massa_gorda']}kg" if diag["massa_magra"] > 0 else "Informe % BF",
                    size=13, weight=ft.FontWeight.BOLD, color=COR_VERDE if diag["massa_magra"] > 0 else pal["texto"],
                ),
            ], spacing=2),
            bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True,
        )
        box_rcq = ft.Container(
            content=ft.Column([
                ft.Text("RCQ / Cintura-Estatura", size=10, color=pal["sub"]),
                ft.Text(f"{diag['rcq'] or '--'} / {diag['rcest'] or '--'}", size=13, weight=ft.FontWeight.BOLD, color=pal["texto"]),
            ], spacing=2),
            bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True,
        )
        box_sim = ft.Container(
            content=ft.Column([
                ft.Text("Simetria Ombro/Quadril", size=10, color=pal["sub"]),
                ft.Text(f"{diag['simetria'] or '--'}", size=13, weight=ft.FontWeight.BOLD, color=COR_VERDE if diag["simetria"] else pal["texto"]),
            ], spacing=2),
            bgcolor=pal["subcard"], padding=10, border_radius=8, expand=True,
        )

        card_diag = card(
            ft.Column([
                ft.Row([
                    ft.Icon(ft.Icons.MONITOR_HEART_ROUNDED, color=COR_VERDE, size=20),
                    ft.Text("DIAGN\u00d3STICO DE SA\u00daDE & PERFORMANCE", size=13, weight=ft.FontWeight.BOLD, color=COR_VERDE, expand=True),
                ]),
                ft.Row([box_imc, box_massa], spacing=8),
                ft.Row([box_rcq, box_sim], spacing=8),
                ft.Container(
                    content=ft.Column([
                        ft.Text(f"Sa\u00fade: {diag['saude_status']}", size=12, weight=ft.FontWeight.BOLD, color=diag["saude_cor"]),
                        ft.Text(diag["saude_txt"], size=11, color=pal["sub"]),
                    ], spacing=2),
                    bgcolor=pal["subcard"], padding=10, border_radius=8,
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text(f"Performance: {diag['perf_status']}", size=12, weight=ft.FontWeight.BOLD, color=COR_VERDE),
                        ft.Text(diag["perf_txt"], size=11, color=pal["sub"]),
                        ft.Text(diag["sim_txt"], size=11, color=pal["texto"]),
                    ], spacing=3),
                    bgcolor=pal["subcard"], padding=10, border_radius=8,
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Radar da Meta & Estrat\u00e9gia por Bi\u00f3tipo", size=12, weight=ft.FontWeight.BOLD, color="#38BDF8"),
                        ft.Text(diag["radar_txt"], size=11, color=pal["texto"]),
                        ft.Text(diag["bio_dica"], size=11, italic=True, color=pal["sub"]),
                    ], spacing=3),
                    bgcolor=pal["subcard"], padding=10, border_radius=8,
                ),
            ], spacing=8),
            borda=COR_VERDE,
        )
        area_diagnostico.controls.append(card_diag)

        hist = obter_historico_avaliacoes(limite=6)
        if hist:
            linhas_h = [ft.Text("HIST\u00d3RICO DE AVALIA\u00c7\u00d5ES (TOQUE NA LIXEIRA PARA REMOVER)", size=11, weight=ft.FontWeight.BOLD, color=COR_VERDE)]
            for h in hist:
                rid = h.get("row_id")
                dt_str = h.get("data", "--")
                resumo = (
                    f"{dt_str} \u2022 Peso: {h.get('peso', '--')} kg | BF: {h.get('gordura', '--')}% | "
                    f"Cintura: {h.get('cintura', '--')} cm | Quadril: {h.get('quadril', '--')} cm"
                )
                linhas_h.append(
                    ft.Row([
                        ft.Text(resumo, size=11, color=pal["sub"], expand=True),
                        ft.IconButton(
                            ft.Icons.DELETE_OUTLINE_ROUNDED,
                            icon_color="#F87171",
                            icon_size=18,
                            tooltip="Excluir este registro",
                            on_click=lambda e, r_id=rid, d_s=dt_str: confirmar_exclusao_item(r_id, d_s),
                        ),
                    ], spacing=4)
                )
            area_diagnostico.controls.append(card(ft.Column(linhas_h, spacing=2)))

    def salvar_dados(e):
        if not (tf_peso.value or "").strip():
            mostrar_aviso(page, "Informe pelo menos o Peso Atual (kg) para gerar o diagn\u00f3stico.")
            return
        av = registrar_avaliacao({
            "altura": tf_altura.value,
            "idade": tf_idade.value,
            "sexo": dd_sexo.value,
            "biotipo": dd_biotipo.value,
            "peso": tf_peso.value,
            "gordura": tf_bf.value,
            "cintura": tf_cintura.value,
            "quadril": tf_quadril.value,
            "ombros": tf_ombros.value,
            "torax": tf_torax.value,
            "coxa": tf_coxa.value,
            "panturrilha": tf_pant.value,
            "braco": tf_braco.value,
        })
        if av.get("gordura") and not (tf_bf.value or "").strip():
            tf_bf.value = str(av["gordura"])
        renderizar_diagnostico()
        mostrar_aviso(page, "Avalia\u00e7\u00e3o salva e diagn\u00f3stico atualizado no Painel!")
        _notificar_atualizacao()

    form_perfil = card(ft.Column([
        ft.Text("1. PERFIL ESTRUTURAL & BI\u00d3TIPO", size=13, weight=ft.FontWeight.BOLD, color=COR_VERDE),
        ft.Row([tf_altura, tf_idade], spacing=8),
        ft.Row([dd_sexo, dd_biotipo], spacing=8),
    ], spacing=8))

    form_medidas = card(ft.Column([
        ft.Text("2. COMPOSI\u00c7\u00c3O CORPORAL & PER\u00cdMETROS (CM)", size=13, weight=ft.FontWeight.BOLD, color=COR_VERDE),
        ft.Row([tf_peso, tf_bf], spacing=8),
        ft.Row([tf_cintura, tf_quadril], spacing=8),
        ft.Row([tf_ombros, tf_torax], spacing=8),
        ft.Row([tf_coxa, tf_pant, tf_braco], spacing=8),
        ft.FilledButton(
            "Salvar Medidas & Gerar Diagn\u00f3stico",
            icon=ft.Icons.ANALYTICS_ROUNDED,
            bgcolor=COR_DESTAQUE,
            color=ft.Colors.WHITE,
            on_click=salvar_dados,
            width=500,
        ),
                ft.OutlinedButton(
                    "Histórico & Comparação de Medidas",
                    icon=ft.Icons.HISTORY_ROUNDED,
                    style=ft.ButtonStyle(
                        color="#4ADE80",
                        side=ft.BorderSide(1.2, "#4ADE80"),
                    ),
                    on_click=lambda e: _abrir_modal_historico(page, on_refresh=on_refresh if "on_refresh" in locals() else None),
                    width=500,
                ),
        ft.OutlinedButton(
            "Excluir Medidas",
            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
            icon_color="#F87171",
            on_click=abrir_gerenciador_exclusao,
            width=500,
        ),
    ], spacing=8))

    renderizar_diagnostico()
    return ft.SafeArea(
        content=ft.Column([form_perfil, form_medidas, area_diagnostico], spacing=10),
        expand=True,
    )
