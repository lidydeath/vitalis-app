import base64
import flet as ft


def _classificar_movimento(nome: str) -> str:
    n = (nome or "").lower()
    if any(k in n for k in ("p\u00e9lvica", "pelvica", "ponte", "hip thrust")):
        return "hip_thrust"
    if any(k in n for k in ("stiff", "flexora", "bom dia")):
        return "hinge_curl"
    if any(k in n for k in ("abdutora", "abdu\u00e7\u00e3o", "coice", "adutora")):
        return "abduction_kickback"
    if any(k in n for k in ("face pull", "remada", "puxada", "supino", "eleva\u00e7\u00e3o", "y-t-w")):
        return "posture_row"
    if any(k in n for k in ("prancha", "dead bug", "pallof", "abdominal", "panturrilha")):
        return "core_plank"
    return "squat_lunge"


def _svg_4d_hud(tipo: str, pct: float) -> str:
    # pct varia de 0.0 (Posicao Inicial) ate 1.0 (Pico de Contracao)
    p = max(0.0, min(1.0, pct))
    ativo = p >= 0.55
    angulo = int(95 + p * 85) if tipo != "core_plank" else 180
    status_fase = f"{angulo}\u00b0 (PICO DE CONTRA\u00c7\u00c3O)" if ativo else f"{angulo}\u00b0 (FASE EXC\u00caNTRICA)"

    if tipo == "hip_thrust":
        qy = round(136 - p * 34, 1)
        by = round(qy - 7, 1)
        vetor_lbl = "VERTICAL M\u00c1XIMO"
        cena = (
            '<rect x="38" y="102" width="54" height="62" rx="8" fill="#232B38" stroke="#475569" stroke-width="1.5"/>'
            f'<path d="M 78 96 Q 118 {qy - 6} 156 {qy} L 216 104 L 222 162 L 204 162 L 198 118 L 154 {qy + 16} Q 116 {qy + 12} 76 112 Z" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            '<circle cx="68" cy="82" r="12" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            f'<ellipse cx="152" cy="{qy + 7}" rx="28" ry="18" fill="url(#calorMuscular)" opacity="{0.45 + p * 0.5:.2f}"/>'
            f'<ellipse cx="182" cy="{(qy + 104)/2:.1f}" rx="26" ry="12" transform="rotate(8 182 {(qy + 104)/2:.1f})" fill="url(#calorMuscular)" opacity="{0.35 + p * 0.45:.2f}"/>'
            f'<line x1="84" y1="98" x2="152" y2="{qy + 6}" stroke="#4ADE80" stroke-width="3.5" stroke-linecap="round"/>'
            f'<line x1="152" y1="{qy + 6}" x2="208" y2="108" stroke="#38BDF8" stroke-width="3" stroke-dasharray="4,2"/>'
            '<line x1="208" y1="108" x2="213" y2="158" stroke="#38BDF8" stroke-width="3"/>'
            f'<circle cx="152" cy="{qy + 6}" r="7" fill="#FF6D00" stroke="#FFF" stroke-width="1.5"/>'
            '<circle cx="208" cy="108" r="6" fill="#38BDF8" stroke="#FFF" stroke-width="1.5"/>'
            f'<line x1="126" y1="{by}" x2="178" y2="{by}" stroke="#E2E8F0" stroke-width="4.5" stroke-linecap="round"/>'
            f'<circle cx="124" cy="{by}" r="13" fill="#1E293B" stroke="#94A3B8" stroke-width="3"/>'
            f'<circle cx="178" cy="{by}" r="13" fill="#1E293B" stroke="#94A3B8" stroke-width="3"/>'
            '<path d="M 152 146 L 152 84" stroke="url(#setaVetor)" stroke-width="4" stroke-linecap="round"/>'
            '<polygon points="152,76 145,88 159,88" fill="#FF9100"/>'
            '<path d="M 226 144 L 226 98" stroke="url(#setaVetor)" stroke-width="3.5" stroke-linecap="round"/>'
            '<polygon points="226,90 220,101 232,101" fill="#FF9100"/>'
        )
        alvo_x, alvo_y = 152, qy + 6
    elif tipo == "hinge_curl":
        tx = round(185 - p * 45, 1)
        ty = round(112 - p * 44, 1)
        vetor_lbl = "CADEIA POSTERIOR"
        cena = (
            f'<path d="M 114 162 L 118 106 L {tx} {ty} L {tx + 12} {ty + 14} L 132 114 L 128 162 Z" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            f'<circle cx="{tx + 14}" cy="{ty - 10}" r="11" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            f'<ellipse cx="122" cy="128" rx="14" ry="26" fill="url(#calorMuscular)" opacity="{0.45 + p * 0.5:.2f}"/>'
            f'<line x1="122" y1="108" x2="{tx + 4}" y2="{ty + 6}" stroke="#4ADE80" stroke-width="3.5" stroke-linecap="round"/>'
            f'<circle cx="122" cy="108" r="7" fill="#FF6D00" stroke="#FFF" stroke-width="1.5"/>'
            f'<line x1="{tx}" y1="{ty + 10}" x2="{tx}" y2="{ty + 46}" stroke="#94A3B8" stroke-width="3.5"/>'
            f'<rect x="{tx - 14}" y="{ty + 44}" width="28" height="9" rx="4" fill="#FF6D00"/>'
            '<path d="M 186 106 Q 170 72 144 64" fill="none" stroke="url(#setaVetor)" stroke-width="3.5"/>'
            '<polygon points="138,63 148,60 146,70" fill="#FF9100"/>'
        )
        alvo_x, alvo_y = 122, 108
    elif tipo == "abduction_kickback":
        px = round(142 + p * 74, 1)
        py = round(158 - p * 44, 1)
        vetor_lbl = "EXTENS\u00c3O / ABDU\u00c7\u00c3O"
        cena = (
            '<line x1="82" y1="42" x2="82" y2="164" stroke="#475569" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M 124 64 L 140 64 L 142 108 L 138 162 L 122 162 L 124 108 Z" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            f'<path d="M 134 104 L {px} {py} L {px - 6} {py + 12} L 126 114 Z" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            '<circle cx="132" cy="50" r="11" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            f'<ellipse cx="138" cy="106" rx="22" ry="16" fill="url(#calorMuscular)" opacity="{0.5 + p * 0.45:.2f}"/>'
            '<line x1="132" y1="64" x2="132" y2="104" stroke="#4ADE80" stroke-width="3.5" stroke-linecap="round"/>'
            f'<line x1="132" y1="106" x2="{px}" y2="{py + 4}" stroke="#38BDF8" stroke-width="3"/>'
            '<circle cx="132" cy="106" r="7" fill="#FF6D00" stroke="#FFF" stroke-width="1.5"/>'
            '<path d="M 152 152 Q 190 144 214 118" fill="none" stroke="url(#setaVetor)" stroke-width="3.5"/>'
            '<polygon points="218,113 208,116 215,124" fill="#FF9100"/>'
        )
        alvo_x, alvo_y = 138, 106
    elif tipo == "posture_row":
        mx = round(105 + p * 56, 1)
        vetor_lbl = "RETRA\u00c7\u00c3O ESCAPULAR"
        cena = (
            '<line x1="65" y1="42" x2="65" y2="164" stroke="#475569" stroke-width="6" stroke-linecap="round"/>'
            f'<line x1="65" y1="90" x2="{mx}" y2="90" stroke="#FF6D00" stroke-width="3"/>'
            '<path d="M 164 64 L 182 64 L 184 114 L 194 162 L 178 162 L 172 118 L 164 162 L 150 162 L 160 114 Z" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            '<circle cx="173" cy="50" r="11" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            f'<ellipse cx="175" cy="82" rx="18" ry="20" fill="url(#calorMuscular)" opacity="{0.45 + p * 0.5:.2f}"/>'
            '<line x1="173" y1="64" x2="173" y2="112" stroke="#4ADE80" stroke-width="3.5" stroke-linecap="round"/>'
            f'<line x1="173" y1="78" x2="{mx}" y2="90" stroke="#38BDF8" stroke-width="3.5" stroke-linecap="round"/>'
            '<circle cx="173" cy="78" r="7" fill="#FF6D00" stroke="#FFF" stroke-width="1.5"/>'
            '<path d="M 104 74 L 154 74" stroke="url(#setaVetor)" stroke-width="3.5"/>'
            '<polygon points="160,74 150,69 150,79" fill="#FF9100"/>'
        )
        alvo_x, alvo_y = 173, 78
    elif tipo == "core_plank":
        qy = round(122 - p * 10, 1)
        vetor_lbl = "ANTI-EXTENS\u00c3O CORE"
        cena = (
            f'<path d="M 74 102 L 156 {qy} L 234 144 L 228 156 L 154 {qy + 14} L 72 116 Z" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            '<circle cx="62" cy="96" r="11" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            '<path d="M 76 112 L 76 154 L 106 154" fill="none" stroke="#94A3B8" stroke-width="5" stroke-linecap="round"/>'
            f'<ellipse cx="146" cy="{qy + 7}" rx="34" ry="13" fill="url(#calorMuscular)" opacity="{0.55 + p * 0.4:.2f}"/>'
            f'<line x1="76" y1="106" x2="156" y2="{qy + 4}" stroke="#4ADE80" stroke-width="3.5" stroke-linecap="round"/>'
            f'<circle cx="156" cy="{qy + 4}" r="7" fill="#FF6D00" stroke="#FFF" stroke-width="1.5"/>'
        )
        alvo_x, alvo_y = 156, qy + 4
    else:
        qy = round(84 + p * 34, 1)
        jx = round(154 + p * 26, 1)
        vetor_lbl = "EMPURRE VERTICAL"
        cena = (
            f'<path d="M 134 {qy - 34} L 150 {qy - 34} L 146 {qy} L {jx + 8} 122 L 174 162 L 158 162 L {jx - 6} 126 L 130 {qy + 12} Z" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            f'<circle cx="144" cy="{qy - 48}" r="11" fill="url(#corpoGrad)" stroke="#64748B" stroke-width="1.5"/>'
            f'<ellipse cx="{(138 + jx)/2:.1f}" cy="{(qy + 122)/2:.1f}" rx="24" ry="15" transform="rotate(24 {(138 + jx)/2:.1f} {(qy + 122)/2:.1f})" fill="url(#calorMuscular)" opacity="{0.45 + p * 0.5:.2f}"/>'
            f'<line x1="142" y1="{qy - 34}" x2="136" y2="{qy + 2}" stroke="#4ADE80" stroke-width="3.5" stroke-linecap="round"/>'
            f'<line x1="136" y1="{qy + 2}" x2="{jx}" y2="122" stroke="#38BDF8" stroke-width="3"/>'
            f'<circle cx="136" cy="{qy + 2}" r="7" fill="#FF6D00" stroke="#FFF" stroke-width="1.5"/>'
            f'<circle cx="{jx}" cy="122" r="6" fill="#38BDF8" stroke="#FFF" stroke-width="1.5"/>'
            '<path d="M 108 82 L 108 134" stroke="url(#setaVetor)" stroke-width="3.5"/>'
            '<polygon points="108,142 102,131 114,131" fill="#FF9100"/>'
        )
        alvo_x, alvo_y = 136, qy + 2

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="340" height="190" viewBox="0 0 340 190">'
        '<defs>'
        '<radialGradient id="bgHud" cx="40%" cy="50%" r="70%">'
        '<stop offset="0%" stop-color="#1E2736"/><stop offset="100%" stop-color="#0D1117"/>'
        '</radialGradient>'
        '<linearGradient id="corpoGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        '<stop offset="0%" stop-color="#475569"/><stop offset="100%" stop-color="#1E293B"/>'
        '</linearGradient>'
        '<radialGradient id="calorMuscular" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#FFD54F"/><stop offset="45%" stop-color="#FF6D00"/><stop offset="100%" stop-color="#DD2C00" stop-opacity="0"/>'
        '</radialGradient>'
        '<linearGradient id="setaVetor" x1="0%" y1="100%" x2="0%" y2="0%">'
        '<stop offset="0%" stop-color="#FF6D00" stop-opacity="0.2"/><stop offset="100%" stop-color="#FFB74D"/>'
        '</linearGradient>'
        '</defs>'
        '<rect width="340" height="190" rx="14" fill="url(#bgHud)"/>'
        '<line x1="20" y1="163" x2="320" y2="163" stroke="#334155" stroke-width="2"/>'
        '<path d="M 10 26 L 10 10 L 26 10" fill="none" stroke="#64748B" stroke-width="2"/>'
        '<path d="M 314 10 L 330 10 L 330 26" fill="none" stroke="#64748B" stroke-width="2"/>'
        '<path d="M 10 164 L 10 180 L 26 180" fill="none" stroke="#4ADE80" stroke-width="2"/>'
        '<path d="M 314 180 L 330 180 L 330 164" fill="none" stroke="#64748B" stroke-width="2"/>'
        '<line x1="12" y1="45" x2="12" y2="145" stroke="#475569" stroke-width="1.5" stroke-dasharray="2,4"/>'
        '<line x1="328" y1="45" x2="328" y2="145" stroke="#475569" stroke-width="1.5" stroke-dasharray="2,4"/>'
        f'{cena}'
        '<polyline points="116,96 196,34 218,34" fill="none" stroke="#4ADE80" stroke-width="1.2"/>'
        '<text x="222" y="30" fill="#CBD5E1" font-size="7.5" font-family="sans-serif">ALINHAMENTO POSTURAL:</text>'
        '<text x="222" y="40" fill="#4ADE80" font-size="8.5" font-weight="bold" font-family="sans-serif">100% NEUTRO</text>'
        f'<polyline points="{alvo_x},{alvo_y} 214,72 224,72" fill="none" stroke="#FF9100" stroke-width="1.2"/>'
        '<text x="228" y="68" fill="#CBD5E1" font-size="7.5" font-family="sans-serif">\u00c2NGULO ARTICULAR:</text>'
        f'<text x="228" y="78" fill="#FF9100" font-size="8" font-weight="bold" font-family="sans-serif">{status_fase}</text>'
        '<text x="234" y="132" fill="#CBD5E1" font-size="7.5" font-family="sans-serif">VETOR DE FOR\u00c7A:</text>'
        f'<text x="234" y="142" fill="#FF6D00" font-size="8" font-weight="bold" font-family="sans-serif">{vetor_lbl}</text>'
        '</svg>'
    )


def criar_visual_exercicio(nome_exercicio: str, escuro: bool = True) -> ft.Container:
    tipo = _classificar_movimento(nome_exercicio)
    estado = {"pct": 1.0}

    def gerar_src(pct: float) -> str:
        b64 = base64.b64encode(_svg_4d_hud(tipo, pct).encode("utf-8")).decode("ascii")
        return f"data:image/svg+xml;base64,{b64}"

    img = ft.Image(src=gerar_src(1.0), width=340, height=190, fit="contain")
    btn_ini = ft.OutlinedButton("[ 1. Posi\u00e7\u00e3o Inicial ]", expand=True)
    btn_exec = ft.FilledButton("[ 2. Pico de Contra\u00e7\u00e3o (Ativo) ]", bgcolor="#E85D3F", color=ft.Colors.WHITE, expand=True)
    slider = ft.Slider(min=0, max=100, value=100, active_color="#E85D3F", inactive_color="#334155")

    def aplicar_pct(val_pct: float, atualizar_slider: bool = True):
        estado["pct"] = val_pct
        img.src = gerar_src(val_pct)
        ativo = val_pct >= 0.55
        btn_exec.bgcolor = "#E85D3F" if ativo else "#262B35"
        if atualizar_slider:
            slider.value = round(val_pct * 100)
            slider.update()
        img.update()
        btn_exec.update()

    btn_ini.on_click = lambda e: aplicar_pct(0.0, True)
    btn_exec.on_click = lambda e: aplicar_pct(1.0, True)
    slider.on_change = lambda e: aplicar_pct((e.control.value or 0) / 100.0, False)

    return ft.Container(
        content=ft.Column(
            [
                ft.Container(content=img, alignment=ft.Alignment(0, 0)),
                ft.Row([btn_ini, btn_exec], spacing=8),
                ft.Row([
                    ft.Text("4D Motion", size=10, color="#94A3B8", weight=ft.FontWeight.BOLD),
                    ft.Container(content=slider, expand=True),
                ], spacing=4),
            ],
            spacing=6,
        ),
        bgcolor="#11161F" if escuro else "#1E293B",
        padding=10,
        border_radius=14,
        border=ft.Border.all(1, "#334155"),
    )
