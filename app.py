import streamlit as st
from database import criar_tabela, inserir_habito, listagem, limpeza, deletar
from datetime import date
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

local_css("style.css")
criar_tabela()
limpeza()

st.sidebar.title("Navegação")
pagina_atual = st.sidebar.radio("Ir para: ", ["Home", "Gráficos", "Histórico"])

dados = listagem()
if not dados.empty:
    dados_tratados = dados.drop(columns=["id"])
    dados_tratados.columns = ["Data", "Hábito", "Valor", "Unidade"]
else:
    dados_tratados = None

if pagina_atual == "Home":
    if "quantidade_salva" not in st.session_state:
        st.session_state.quantidade_salva = 0.0

    st.title("Tracker de Hábitos")
    st.subheader("Home Page")
    nome = st.text_input("Qual hábito foi realizado?: ").strip().capitalize()
    
    c1, c2, c3 = st.columns([0.5, 3, 0.5])
    passo_escolhido = st.select_slider("Sensibilidade", options=[0.01,0.1,1.0,10.0,100.0])
    with c1:
        st.markdown("<br>", unsafe_allow_html=True) # Espaçador HTML mais preciso
        if st.button("➖"):
            st.session_state.quantidade_salva -= passo_escolhido
            st.rerun() # Força a atualização imediata da tela

    with c3:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("➕"):
            st.session_state.quantidade_salva += passo_escolhido
            st.rerun() # Força a atualização imediata da tela

    with c2:
        # O segredo: usamos o session_state como o value inicial
        quantidade = st.number_input(
            "Quantidade:",
            min_value=0.0,
            step=0.01,
            value=float(st.session_state.quantidade_salva),
            format="%.2f"
        )
        # Só atualizamos a memória se o valor do input for DIFERENTE do que já temos
        if quantidade != st.session_state.quantidade_salva:
            st.session_state.quantidade_salva = quantidade
    unid = st.selectbox("Unidade", ["Km", "ml", "páginas", "litros", "minutos", "horas"])

    if st.button("Salvar hábito!"):
        hoje = date.today()
        inserir_habito(hoje, nome, quantidade, unid)
        st.success(f"Hábito {nome} registrado com sucesso!")

elif pagina_atual == "Histórico":
    st.title("Tracker de Hábitos")
    st.subheader("Histórico de Hábitos")
    if dados_tratados is not None:
        st.dataframe(dados_tratados)
        with st.expander("Área de exclusão"):
            opcoes_exclusao = {
            f"{row['nome']} - {row['data']} ({row['valor']} {row['unidade']})": row['id'] 
            for index, row in dados.iterrows()
            }
            escolha = st.selectbox("Selecione o registro exato para excluir:", list(opcoes_exclusao.keys()))
            id_para_deletar = opcoes_exclusao[escolha]
            if st.button("Excluir Registro!"):
                deletar(id_para_deletar)
                st.success("Registro removido com sucesso!")
                st.rerun()
    else:
        st.info("Ainda não há dados registrados.")

elif pagina_atual == "Gráficos":   
    st.header("Tracker de Hábitos") 
    st.subheader("Gráfico de Barras:")
    if dados_tratados is not None:
        st.bar_chart(data=dados_tratados, x="Hábito", y="Valor")
        
        st.subheader("Resumo por Hábito:")
        resumo = dados_tratados.groupby("Hábito")["Valor"].sum().reset_index()
        st.dataframe(resumo, column_config={"Valor": st.column_config.NumberColumn(format="%.2f")},
        use_container_width=True,
        hide_index=True
        )
    else:
        st.warning("Sem dados cadastrados para gerar gráfico")
