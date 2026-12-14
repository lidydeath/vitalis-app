import flet as ft

LARANJA_NEON = "#FF5F1F"
LARANJA_BRILHO = "#FF9E75"
ACO_ESCURO = "#1A2029"
ACO_MEDIO = "#384152"
ACO_CLARO = "#94A3B8"


def _svg_icon(nome: str, ativo: bool, size: int = 24) -> str:
    energia = LARANJA_NEON if ativo else ACO_CLARO
    brilho = LARANJA_BRILHO if ativo else "#CBD5E1"
    aco_fundo = "#261812" if ativo else ACO_ESCURO
    borda = LARANJA_NEON if ativo else ACO_MEDIO

    if nome == "painel":
        corpo = f"""
        <polygon points="16,2 28,7 26,21 16,30 6,21 4,7" fill="{aco_fundo}" stroke="{borda}" stroke-width="2.1"/>
        <polyline points="7,16 11,16 14,9 17,23 20,14 25,14" fill="none" stroke="{energia}" stroke-width="2.2" stroke-linecap="square"/>
        """
    elif nome == "medidas":
        corpo = f"""
        <polygon points="16,2 30,16 16,30 2,16" fill="{aco_fundo}" stroke="{borda}" stroke-width="2"/>
        <circle cx="16" cy="16" r="6" fill="none" stroke="{energia}" stroke-width="1.8"/>
        <polygon points="16,8 18.5,16 16,24 13.5,16" fill="{energia}"/>
        <circle cx="16" cy="16" r="1.8" fill="{brilho}"/>
        """
    elif nome == "treinos":
        corpo = f"""
        <polygon points="3,10 7,8 7,24 3,22" fill="{aco_fundo}" stroke="{borda}" stroke-width="1.8"/>
        <polygon points="7,6 11,5 11,27 7,26" fill="{aco_fundo}" stroke="{energia}" stroke-width="2"/>
        <line x1="11" y1="16" x2="21" y2="16" stroke="{energia}" stroke-width="3"/>
        <polygon points="21,5 25,6 25,26 21,27" fill="{aco_fundo}" stroke="{energia}" stroke-width="2"/>
        <polygon points="25,8 29,10 29,22 25,24" fill="{aco_fundo}" stroke="{borda}" stroke-width="1.8"/>
        """
    elif nome == "dieta":
        corpo = f"""
        <polygon points="16,2 27,8 27,24 16,30 5,24 5,8" fill="{aco_fundo}" stroke="{borda}" stroke-width="2"/>
        <polygon points="16,7 22,14 19,24 13,24 10,14" fill="none" stroke="{energia}" stroke-width="1.8"/>
        <polygon points="17,10 13,17 16,17 15,23 20,16 17,16" fill="{brilho}"/>
        """
    elif nome == "relogio":
        corpo = f"""
        <polyline points="2,9 8,13 6,17 2,15" fill="none" stroke="{borda}" stroke-width="1.8"/>
        <polyline points="30,9 24,13 26,17 30,15" fill="none" stroke="{borda}" stroke-width="1.8"/>
        <polygon points="11,4 21,4 26,11 26,21 21,28 11,28 6,21 6,11" fill="{aco_fundo}" stroke="{borda}" stroke-width="2"/>
        <polyline points="16,9 16,16 21,19" fill="none" stroke="{energia}" stroke-width="2.2" stroke-linecap="square"/>
        """
    else:  # config
        corpo = f"""
        <polygon points="16,2 21,6 27,6 27,12 30,16 27,20 27,26 21,26 16,30 11,26 5,26 5,20 2,16 5,12 5,6 11,6" fill="{aco_fundo}" stroke="{borda}" stroke-width="1.8"/>
        <circle cx="16" cy="16" r="5" fill="none" stroke="{energia}" stroke-width="2.2"/>
        <circle cx="16" cy="16" r="2" fill="{brilho}"/>
        """

    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="{size}" height="{size}">{corpo}</svg>'


def icone_valkyrie(nome: str, ativo: bool = False, size: int = 24) -> ft.Image:
    svg_str = _svg_icon(nome, ativo=ativo, size=size)
    return ft.Image(src=svg_str, width=size, height=size, fit="contain")
