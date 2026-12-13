from datetime import date
import flet as ft
from core.bioimpedance import analisar_composicao_corporal
from database.crud import listar_medidas, obter_perfil, salvar_medida
from views.ui_components import COR_CARD, COR_PRIMARIA, card_metrica, mostrar_aviso, secao_titulo


def build_view(page: ft.Page, on_refresh) -> ft.Column:
    perfil = obter_perfil()
    medidas = listar_medidas()
    ultima = medidas[-1] if medidas else None

    c_data = ft.TextField(label="Data (AAAA-MM-DD)", value=str(date.today()), dense=True)
    c_peso = ft.TextField(label="Peso (kg)", value=str(ultima["peso_kg"]) if ultima else "52.8", keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    c_pescoco = ft.TextField(label="Pescoço (cm)", value=str(ultima["pescoco_cm"]) if ultima else "31.0", keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    c_cintura = ft.TextField(label="Cintura (cm)", value=str(ultima["cintura_cm"]) if ultima else "66.0", keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    c_quadril = ft.TextField(label="Quadril (cm)", value=str(ultima["quadril_cm"]) if ultima else "94.0", keyboard_type=ft.KeyboardType.NUMBER, dense=True, expand=True)
    c_bf = ft.TextField(label="% Gordura Watch (opcional)", hint_text="Ex: 27.5 (vazio = calcular)", keyboard_type=ft.KeyboardType.NUMBER, dense=True)
    c_obs = ft.TextField(label="Observações", hint_text="Jejum, ciclo, retenção...", dense=True)

    def salvar_clique(e):
        try:
            peso = float(c_peso.value.replace(",", "."))
            pescoco = float(c_pescoco.value.replace(",", "."))
            cintura = float(c_cintura.value.replace(",", "."))
            quadril = float(c_quadril.value.replace(",", "."))
            bf_txt = c_bf.value.strip().replace(",", ".")
            analise = analisar_composicao_corporal(
                peso, float(perfil.get("altura_cm", 160.0)), pescoco, cintura, quadril,
                perfil.get("sexo", "Feminino"), float(bf_txt) if bf_txt else None,
            )
            analise.update({"data": c_data.value.strip() or str(date.today()), "pescoco_cm": pescoco, "cintura_cm": cintura, "quadril_cm": quadril, "observacoes": c_obs.value.strip()})
            salvar_medida(analise)
            mostrar_aviso(page, "Avaliação corporal salva com sucesso!")
            on_refresh()
        except Exception as err:
            mostrar_aviso(page, f"Confira os números digitados: {err}", erro=True)

    form = ft.Container(
        content=ft.Column([
            secao_titulo("Nova Avaliação Corporal"), c_data,
            ft.Row([c_peso, c_pescoco], spacing=8), ft.Row([c_cintura, c_quadril], spacing=8),
            c_bf, c_obs,
            ft.FilledButton("Salvar e Analisar", on_click=salvar_clique, bgcolor=COR_PRIMARIA, width=400),
        ], spacing=10),
        bgcolor=COR_CARD, padding=14, border_radius=12, border=ft.Border.all(1, ft.Colors.GREY_200),
    )

    itens = [form]
    if ultima:
        diag = analisar_composicao_corporal(ultima["peso_kg"], float(perfil.get("altura_cm", 160.0)), ultima["pescoco_cm"], ultima["cintura_cm"], ultima["quadril_cm"], perfil.get("sexo", "Feminino"), ultima["bf_percent"])
        itens.append(secao_titulo(f"Diagnóstico Atual ({ultima['data']})"))
        itens.append(ft.Row([
            card_metrica("% Gordura", f"{ultima['bf_percent']:.1f}%", f"Gorda: {ultima['massa_gorda_kg']:.1f} kg"),
            card_metrica("Massa Magra", f"{ultima['massa_magra_kg']:.1f} kg", f"FFMI: {ultima['ffmi']:.1f}"),
        ], spacing=8))
        itens.append(ft.Row([
            card_metrica("RCQ (Cintura/Quadril)", f"{ultima['rcq']:.2f}", diag["rcq_status"]),
            card_metrica("RCE (Cintura/Altura)", f"{ultima['rce']:.2f}", diag["rce_status"]),
        ], spacing=8))

    if len(medidas) > 1:
        itens.append(secao_titulo("Histórico Recente"))
        for r in reversed(medidas[-5:]):
            itens.append(ft.Container(
                content=ft.Row([ft.Text(r["data"], weight=ft.FontWeight.BOLD, size=13), ft.Text(f"{r['peso_kg']:.1f} kg | BF {r['bf_percent']:.1f}% | MM {r['massa_magra_kg']:.1f} kg", size=12)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                bgcolor=COR_CARD, padding=10, border_radius=8, border=ft.Border.all(1, ft.Colors.GREY_200),
            ))
    return ft.Column(itens, spacing=12)
