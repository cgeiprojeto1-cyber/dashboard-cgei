import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Configuração da página e Estilização Visual Premium (Cores do Looker Studio)
st.set_page_config(
    page_title="Sistema FOCO - Dashboard Executivo",
    page_icon="🎯",
    layout="wide"
)

# Injetando CSS para o fundo Vermelho Carmim Vivo e Letras Claras
st.markdown("""
    <style>
    /* Fundo principal em tom Vermelho Carmim/Grena mais vivo e aberto */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #a71d3a 0%, #6e0e22 100%);
        color: white;
    }
    
    /* Configuração global de textos e títulos */
    h1, h2, h3, p, span {
        color: #ffffff !important;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }

    /* Estilizando os cartões de métricas (Mais visíveis, estilo caixas do Looker) */
    [data-testid="stMetric"] {
        background-color: rgba(255, 255, 255, 0.12);
        border: 2px solid #ffca28; /* Borda dourada em volta dos cards */
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.4);
    }
    
    /* Cor do número grande dentro dos cards */
    [data-testid="stMetricValue"] {
        color: #ffffff !important; /* Número em branco para contrastar bem */
        font-weight: bold !important;
    }
    
    /* Cor do rótulo/legenda acima do número */
    [data-testid="stMetricLabel"] p {
        color: #ffca28 !important; /* Texto da legenda em dourado aceso */
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }

    /* Escondendo menus nativos do Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

# 2. Carregando os dados de ambas as abas
@st.cache_data
def carregar_dados_completos():
    try:
        df_krs = pd.read_excel("base.xlsx", sheet_name="RESULTADO_CHAVE")
        df_entregaveis = pd.read_excel("base.xlsx", sheet_name="ENTREGAVEIS")
        
        # Tratamento da porcentagem de conclusão das KRs
        if 'Porcentagem_Conclusao_RC' in df_krs.columns:
            progresso_limpo = df_krs['Porcentagem_Conclusao_RC'].astype(str).str.replace('%', '', regex=False)
            progresso_limpo = progresso_limpo.str.replace(',', '.', regex=False).str.strip()
            df_krs['percentual_conclusao'] = pd.to_numeric(progresso_limpo, errors='coerce').fillna(0.0)
            
            if df_krs['percentual_conclusao'].max() <= 1.0 and df_krs['percentual_conclusao'].sum() > 0:
                df_krs['percentual_conclusao'] = df_krs['percentual_conclusao'] * 100
        else:
            df_krs['percentual_conclusao'] = 0.0
        
        return df_krs, df_entregaveis
    except Exception as e:
        st.error(f"Erro ao ler os dados da planilha: {e}")
        return pd.DataFrame(), pd.DataFrame()

df_krs, df_entregaveis = carregar_dados_completos()

# 3. Renderização da Interface Gráfica
if not df_krs.empty and not df_entregaveis.empty:
    
    # Cabeçalho Principal do Painel
    st.title("🎯 Sistema FOCO — Painel de Resultados-Chave (KRs)")
    st.markdown("Acompanhamento estratégico de objetivos e metas mapeados por Adjuntoria responsável.")
    st.write("---")

    # --- CÁLCULOS INSTITUCIONAIS ---
    total_krs = len(df_krs['ID_Resultado_Chave'].dropna().unique())
    total_entregaveis = len(df_entregaveis)
    progresso_medio = df_krs['percentual_conclusao'].mean()

    # Filtros lógicos para contagem de status pura dos entregáveis
    status_series = df_entregaveis['Situacao'].astype(str).str.upper().str.strip()
    planejados = len(df_entregaveis[status_series == 'PLANEJADO'])
    andamentos = len(df_entregaveis[status_series == 'EM ANDAMENTO'])
    concluidos = len(df_entregaveis[status_series == 'CONCLUÍDO'])
    atrasados = len(df_entregaveis[status_series == 'ATRASADO'])

    # --- LINHA 1: METRICAS MACRO ESTRATÉGICAS ---
    c_macro1, c_macro2, c_macro3 = st.columns(3)
    c_macro1.metric("TOTAL DE RESULTADOS-CHAVE", total_krs)
    c_macro2.metric("PROGRESSO REAL GLOBAL", f"{progresso_medio:.1f}%")
    c_macro3.metric("TOTAL DE ENTREGÁVEIS", total_entregaveis)

    st.write("---")
    st.subheader("📋 Situação Atual dos Entregáveis (Visão Operacional)")
    
    # --- LINHA 2: CARDS DE STATUS (IGUAL AO LOOKER) ---
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📋 PLANEJADOS", planejados)
    c2.metric("🔵 EM ANDAMENTO", andamentos)
    c3.metric("🟢 CONCLUÍDOS", concluidos)
    c4.metric("🔴 ATRASADOS", atrasados)

    st.write("---")

    # --- LINHA 3: GRÁFICOS ANALÍTICOS ---
    col_esquerda, col_direita = st.columns([2, 1])

    with col_esquerda:
        st.subheader("📊 Progresso Médio por Adjuntoria")
        
        # Mapeamento e limpeza do nome da Adjuntoria Responsável
        if 'Adjuntorias_Envolvidass' in df_krs.columns:
            df_krs['lider_nome'] = df_krs['Adjuntorias_Envolvidass'].fillna("Geral")
        elif 'Adjuntorias_Envolvidas' in df_krs.columns:
            df_krs['lider_nome'] = df_krs['Adjuntorias_Envolvidas'].fillna("Geral")
        else:
            df_krs['lider_nome'] = "Geral"
            
        df_agrupado = df_krs.groupby('lider_nome')['percentual_conclusao'].mean().reset_index()
        
        # Gráfico de barras com degradê corporativo indo para o vermelho brilhante
        fig = px.bar(
            df_agrupado, x='percentual_conclusao', y='lider_nome', orientation='h',
            labels={'percentual_conclusao': 'Progresso (%)', 'lider_nome': 'Adjuntoria'},
            color='percentual_conclusao',
            color_continuous_scale=['#ffca28', '#ff4b4b', '#a71d3a'] # Dourado -> Vermelho Vivo -> Carmim
        )
        
        # Customização do Layout - FORÇANDO LETRAS DAS ADJUNTORIAS EM BRANCO CLARO
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)',
            font_color="#ffffff", # Muda o texto de todo o gráfico para branco puro
            height=450, 
            yaxis={
                'categoryorder':'total ascending',
                'tickfont': {'color': '#ffffff', 'size': 12} # Nomes das Adjutorias em Branco Puro
            },
            xaxis={
                'tickfont': {'color': '#ffffff'} # Números da escala horizontal em Branco
            }
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_direita:
        st.subheader("👥 Volumetria por Status")
        df_pizza = pd.DataFrame({
            'Status': ['Planejados', 'Andamento', 'Concluídos', 'Atrasados'],
            'Qtd': [planejados, andamentos, concluidos, atrasados]
        })
        fig_pizza = px.pie(
            df_pizza, values='Qtd', names='Status',
            color_discrete_sequence=['#ffca28', '#1e88e5', '#4caf50', '#f44336'] # Amarelo, Azul, Verde, Vermelho Looker
        )
        fig_pizza.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            font_color="white",
            showlegend=True, 
            legend=dict(
                orientation="h", 
                yanchor="bottom", 
                y=-0.25,
                font={'color': '#ffffff'} # Legendas do gráfico de pizza em Branco
            )
        )
        st.plotly_chart(fig_pizza, use_container_width=True)