import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
from streamlit_autorefresh import st_autorefresh
from datetime import datetime

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="Hespress Intelligence",
    page_icon="🇲🇦",
    layout="wide"
)

# Refresh automatique toutes les 10 secondes
st_autorefresh(interval=10000, key="datarefresh")

# --- CONNEXION À LA BASE ---
def load_data():
    try:
        conn = psycopg2.connect(
            host="127.0.0.1",
            port="5432",
            database="newsdb",
            user="newsuser",
            password="newspass"
        )
        query = """
            SELECT keyword, SUM(frequency) as total_freq 
            FROM top_keywords 
            GROUP BY keyword 
            ORDER BY total_freq DESC
        """
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Erreur : {e}")
        return None

# --- BARRE LATÉRALE ---
with st.sidebar:
    st.image("https://www.hespress.com/wp-content/themes/hespress/img/logo.png", width=200)
    st.markdown("---")
    st.header("⚙️ Paramètres")
    min_freq = st.slider("Seuil de fréquence min", 1, 50, 1)
    st.info(f"Dernière MAJ : {datetime.now().strftime('%H:%M:%S')}")

# --- CORPS PRINCIPAL ---
st.title("🏛️ Hespress Intelligence Command Center")

# --- 🔍 BARRE DE RECHERCHE (RÉALIMENTÉE) ---
search_query = st.text_input("🔍 Rechercher un mot-clé (ex: الصحراء, المنتخب...)", "")

df = load_data()

if df is not None and not df.empty:
    # --- FILTRAGE COMBINÉ ---
    df_filtered = df[df['total_freq'] >= min_freq]
    if search_query:
        df_filtered = df_filtered[df_filtered['keyword'].str.contains(search_query, na=False)]

    # --- KPIs ---
    k1, k2, k3 = st.columns(3)
    with k1:
        st.metric("Mots-clés Uniques", len(df_filtered))
    with k2:
        st.metric("Volume Total", int(df_filtered['total_freq'].sum()))
    with k3:
        top_val = df_filtered.iloc[0]['keyword'] if not df_filtered.empty else "N/A"
        st.metric("Sujet Dominant", top_val)

    st.markdown("---")

    # --- VISUALISATION ---
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🔥 Top Tendances")
        fig_bar = px.bar(df_filtered.head(15), x='total_freq', y='keyword', orientation='h', 
                         color='total_freq', color_continuous_scale='Blues')
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with c2:
        st.subheader("🎯 Part de Voix")
        fig_pie = px.pie(df_filtered.head(10), values='total_freq', names='keyword', hole=0.4)
        st.plotly_chart(fig_pie, use_container_width=True)

    with st.expander("📂 Table des données détaillées"):
        st.dataframe(df_filtered, use_container_width=True)
else:
    st.warning("En attente de nouvelles données...")