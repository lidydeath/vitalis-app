from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="Vitalis | Saúde, Treino e Nutrição",
    page_icon="🌿",
    layout="wide",
)

css_path = Path("assets/style.css")
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

with st.sidebar:
    st.title("🌿 Vitalis")
    st.caption("Saúde, Treino e Nutrição")
    st.divider()
    pagina = st.radio(
        "Menu",
        ["📊 Painel Geral", "📏 Bioimpedância & Medidas", "🏋️ Treinos", "🥗 Dieta & Macros", "⌚ Galaxy Watch"],
    )

st.header(pagina)
st.success("Base visual pronta! No próximo passo vamos ativar os cálculos científicos.")