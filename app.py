"""Interface Streamlit do MetricChat (painel de vendas e chat com IA)."""
import os

import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from metricchat import metricas as m
from metricchat.chat import responder
from metricchat.dados import preparar

load_dotenv()
st.set_page_config(page_title="MetricChat", page_icon="📊", layout="wide")


@st.cache_data
def dados():
    """Carrega e mantém em cache os dados limpos de vendas."""
    return preparar()


def reais(v):
    """Formata um número no padrão monetário brasileiro (ex.: R$ 1.234,56)."""
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


df = dados()
st.sidebar.title("📊 MetricChat")
menu = st.sidebar.radio("Menu", ["Painel", "Conversar com os dados"])

if menu == "Painel":
    st.title("Painel de vendas")
    escolha = st.selectbox("Categoria", ["Todas", *sorted(df["category"].unique())])
    f = m.filtrar(df, None if escolha == "Todas" else escolha)

    # Indicadores principais divididos em duas linhas de 3 colunas
    c = st.columns(3)
    c[0].metric("Receita total", reais(m.receita_total(f)))
    c[1].metric("Pedidos", m.total_pedidos(f))
    c[2].metric("Ticket médio", reais(m.ticket_medio(f)))
    c = st.columns(3)
    c[0].metric("Clientes únicos", m.clientes_unicos(f))
    c[1].metric("Receita por cliente", reais(m.receita_por_cliente(f)))
    c[2].metric("Cancelamento", f"{m.taxa_cancelamento(f):.2f}%".replace(".", ","))

    esq, dir_ = st.columns(2)
    esq.plotly_chart(px.line(m.receita_mensal(f), x="mes", y="revenue", markers=True,
                             title="Receita por mês",
                             labels={"mes": "Mês", "revenue": "R$"}), width="stretch")
    dir_.plotly_chart(px.bar(m.top_cidades(f), x="city", y="revenue",
                             title="Top 5 cidades",
                             labels={"city": "Cidade", "revenue": "R$"}), width="stretch")
else:
    st.title("Converse com seus dados")
    if not os.getenv("OPENROUTER_API_KEY"):
        st.info("Coloque sua OPENROUTER_API_KEY no arquivo .env e reinicie o app.")
        st.stop()
    # Mantém o histórico da conversa enquanto a sessão do navegador estiver aberta
    historico = st.session_state.setdefault("historico", [])
    for msg in historico:
        st.chat_message(msg["role"]).write(msg["content"])
    if pergunta := st.chat_input("Qual foi o melhor mês de vendas?"):
        st.chat_message("user").write(pergunta)
        historico.append({"role": "user", "content": pergunta})
        with st.chat_message("assistant"):
            try:
                with st.spinner("Calculando..."):
                    texto, usadas = responder(df, historico)
                st.write(texto)
                if usadas:
                    st.caption("Ferramentas usadas: " + ", ".join(usadas))
                historico.append({"role": "assistant", "content": texto})
            except Exception as e:
                # Remove a pergunta do histórico em caso de falha para permitir reenvio limpo
                historico.pop()
                st.error(f"Falha ao falar com o modelo ({type(e).__name__}). Tente de novo.")
