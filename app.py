import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# --- 1. EXTRAÇÃO (Extract) ---
def load_data():
    df = pd.read_csv('mgdi_ms_k5p.csv')
    return df

# --- 2. TRANSFORMAÇÃO (Transform) ---
def transform_data(df):
    df.columns = ['Indicador', 'Ano', 'UF', 'Obitos_Estimados', 'Nascidos_Vivos', 'Fator']
    df['Taxa_Mortalidade'] = (df['Obitos_Estimados'] / df['Nascidos_Vivos']) * df['Fator']
    df = df.dropna()
    return df

# --- DICIONÁRIO DE MAPEAMENTO (Novo) ---
# Mapeia o código (que está no seu CSV) para o Nome Exibido
MAPA_UFS = {
    11: "Rondônia", 12: "Acre", 13: "Amazonas", 14: "Roraima", 15: "Pará", 
    16: "Amapá", 17: "Tocantins", 21: "Maranhão", 22: "Piauí", 23: "Ceará", 
    24: "Rio Grande do Norte", 25: "Paraíba", 26: "Pernambuco", 27: "Alagoas", 
    28: "Sergipe", 29: "Bahia", 31: "Minas Gerais", 32: "Espírito Santo", 
    33: "Rio de Janeiro", 35: "São Paulo", 41: "Paraná", 42: "Santa Catarina", 
    43: "Rio Grande do Sul", 50: "Mato Grosso do Sul", 51: "Mato Grosso", 
    52: "Goiás", 53: "Distrito Federal"
}

# --- 3. CARGA E INTERFACE (Load / Visualization) ---
def main():
    st.set_page_config(page_title="Dashboard ETL - Mortalidade Infantil", layout="wide")
    st.title("📊 Visualização de Indicadores de Saúde (ETL)")

    try:
        raw_data = load_data()
        data = transform_data(raw_data)

        # Filtros na Barra Lateral
        st.sidebar.header("Filtros")
        
        # Filtro de Ano
        anos = sorted(data['Ano'].unique())
        ano_selecionado = st.sidebar.selectbox("Selecione o Ano", anos, index=len(anos)-1)
        
        # --- LÓGICA DE SELEÇÃO POR NOME ---
        # Pegamos os códigos de UF presentes no CSV
        codigos_presentes = sorted(data['UF'].unique())
        
        # Criamos uma lista de nomes baseada nos códigos que existem no arquivo
        opcoes_nomes = [MAPA_UFS.get(cod, f"UF {cod}") for cod in codigos_presentes]
        
        # O usuário seleciona pelo NOME
        nomes_selecionados = st.sidebar.multiselect(
            "Selecione as UFs", 
            options=opcoes_nomes, 
            default=opcoes_nomes[:5]
        )

        # Invertemos o dicionário para descobrir o código a partir do nome selecionado
        mapa_reverso = {v: k for k, v in MAPA_UFS.items()}
        codigos_selecionados = [mapa_reverso[nome] for nome in nomes_selecionados]

        # Filtragem dos dados usando os códigos numéricos
        df_filtrado = data[(data['Ano'] == ano_selecionado) & (data['UF'].isin(codigos_selecionados))]

        # Criar uma coluna temporária para exibir nomes no gráfico em vez de números
        df_filtrado = df_filtrado.copy()
        df_filtrado['Nome_UF'] = df_filtrado['UF'].map(MAPA_UFS)

        # Exibição de Métricas
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Óbitos", int(df_filtrado['Obitos_Estimados'].sum()))
        col2.metric("Total Nascidos", int(df_filtrado['Nascidos_Vivos'].sum()))
        col3.metric("Taxa Média", round(df_filtrado['Taxa_Mortalidade'].mean(), 2))

        # Visualizações
        st.subheader(f"Análise de Mortalidade Infantil em {ano_selecionado}")
        
        tab1, tab2 = st.tabs(["Gráfico de Barras", "Dados Brutos"])
        
        with tab1:
            fig, ax = plt.subplots(figsize=(10, 5))
            # Usamos 'Nome_UF' no eixo X para ficar legível
            sns.barplot(data=df_filtrado, x='Nome_UF', y='Taxa_Mortalidade', ax=ax, palette="viridis")
            ax.set_title(f"Taxa de Mortalidade por UF em {ano_selecionado}")
            plt.xticks(rotation=45)
            st.pyplot(fig)

        with tab2:
            st.dataframe(df_filtrado)

    except FileNotFoundError:
        st.error("Arquivo 'mgdi_ms_k5p.csv' não encontrado.")

if __name__ == "__main__":
    main()