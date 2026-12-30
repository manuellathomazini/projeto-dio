"""Interface Streamlit do MetricChat (painel de vendas e chat com IA)."""
import os

import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from metricchat import metricas as m
from metricchat.chat import responder
from metricchat.dados import preparar

load_dotenv()
st.set_page_config(
    page_title="MetricChat",
    page_icon="🌷",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Paleta de cores feminina e elegante (tons de rosa, malva e ameixa suave)
COR_PRIMARIA = "#C2527A"
COR_SECUNDARIA = "#E8A0BF"
COR_GRADE = "#F3D5E2"
COR_TEXTO = "#3D2433"
ESCALA_ROSA = ["#F7D1E0", "#E899B8", "#D46A92", "#C2527A", "#9B72CF"]

# Estilos CSS para cartões de métricas, títulos, sidebar e bolhas de chat
st.markdown(
    """
    <style>
    h1, h2, h3 {
        color: #7A2E52;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FDF0F6 0%, #F9E3EE 100%);
        border-right: 1px solid #F0CBD9;
    }
    /* Mantém o menu lateral fixo, ocultando botões de recolher/expandir e o redimensionador */
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stExpandSidebarButton"],
    [data-testid="stSidebarResizeHandle"],
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    section[data-testid="stSidebar"] h1 {
        color: #A63B67;
        font-size: 1.7rem;
    }
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #F3D5E2;
        border-radius: 16px;
        padding: 14px 12px;
        height: 100%;
        box-shadow: 0 6px 18px rgba(194, 82, 122, 0.08);
    }
    div[data-testid="stMetricLabel"] {
        color: #8C536B;
        font-weight: 600;
        font-size: 0.85rem;
    }
    div[data-testid="stMetricValue"] {
        color: #5E1F3E;
        font-weight: 700;
        font-size: clamp(1.05rem, 1.45vw, 1.45rem);
        white-space: nowrap;
    }
    div[data-testid="stChatMessage"] {
        background: #FFFFFF;
        border: 1px solid #F5DCE6;
        border-radius: 16px;
        padding: 12px 16px;
        margin-bottom: 10px;
        box-shadow: 0 4px 12px rgba(194, 82, 122, 0.05);
    }
    .resumo-executivo {
        background: linear-gradient(90deg, #FDF2F7 0%, #FFFFFF 100%);
        border: 1px solid #F3D5E2;
        border-left: 5px solid #C2527A;
        border-radius: 14px;
        padding: 14px 18px;
        margin: 8px 0 18px 0;
        color: #4A2538;
        font-size: 0.98rem;
        line-height: 1.5;
        box-shadow: 0 4px 14px rgba(194, 82, 122, 0.06);
    }
    .resumo-executivo strong {
        color: #7A2E52;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def estilizar_grafico(fig):
    """Aplica aparência suave e harmoniosa aos gráficos Plotly."""
    fig.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFBFD",
        font={"color": COR_TEXTO},
        title={"font": {"color": "#7A2E52", "size": 17}},
        margin={"l": 20, "r": 20, "t": 55, "b": 20},
        coloraxis_showscale=False,
        xaxis={"gridcolor": COR_GRADE, "showline": False},
        yaxis={"gridcolor": COR_GRADE, "showline": False},
    )
    return fig


@st.cache_data
def dados():
    """Carrega e mantém em cache os dados limpos de vendas."""
    return preparar()


def reais(v):
    """Formata um número no padrão monetário brasileiro (ex.: R$ 1.234,56)."""
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


df = dados()
st.sidebar.title("🌷 MetricChat")
st.sidebar.caption("Análise de vendas com leveza e precisão.")
menu = st.sidebar.radio("Menu", ["Painel", "Conversar com os dados"])
# Exibe o filtro de categoria com todas as opções visíveis apenas na aba do painel
escolha = "Todas"
if menu == "Painel":
    st.sidebar.divider()
    escolha = st.sidebar.radio("Categoria", ["Todas", *sorted(df["category"].unique())])

MESES_PT = {
    "01": "janeiro", "02": "fevereiro", "03": "março", "04": "abril",
    "05": "maio", "06": "junho", "07": "julho", "08": "agosto",
    "09": "setembro", "10": "outubro", "11": "novembro", "12": "dezembro",
}


def formatar_mes(aaaa_mm):
    """Converte 'AAAA-MM' em texto legível em português (ex.: 'dezembro/2025')."""
    ano, mes = aaaa_mm.split("-")
    return f"{MESES_PT.get(mes, mes)}/{ano}"


if menu == "Painel":
    st.title("Painel de vendas")
    st.caption("Acompanhe seus resultados e tendências em tempo real.")
    f = m.filtrar(df, None if escolha == "Todas" else escolha)

    # Resumo executivo gerado 100% em Python (sem custo de API/IA)
    resumo = m.resumo_executivo(f)
    if resumo["melhor_mes"]:
        recompra_txt = f"{resumo['taxa_recompra']:.2f}%".replace(".", ",")
        texto_resumo = (
            f"✨ <strong>Resumo executivo:</strong> "
            f"<strong>{formatar_mes(resumo['melhor_mes'])}</strong> liderou com "
            f"<strong>{reais(resumo['receita_melhor_mes'])}</strong>, "
            f"<strong>{resumo['top_produto']}</strong> foi o produto nº 1 "
            f"(<strong>{reais(resumo['receita_top_produto'])}</strong>) "
            f"e <strong>{resumo['top_cidade']}</strong> concentrou a maior receita. "
            f"A taxa de recompra está em <strong>{recompra_txt}</strong> "
            f"e <strong>{reais(resumo['receita_perdida'])}</strong> foram perdidos em cancelamentos."
        )
        st.markdown(f'<div class="resumo-executivo">{texto_resumo}</div>', unsafe_allow_html=True)

    # Indicadores principais em uma única linha ocupando toda a largura
    c = st.columns(6, gap="small")
    c[0].metric("Receita total", reais(m.receita_total(f)))
    c[1].metric("Pedidos", m.total_pedidos(f))
    c[2].metric("Ticket médio", reais(m.ticket_medio(f)))
    c[3].metric("Clientes únicos", m.clientes_unicos(f))
    c[4].metric("Receita por cliente", reais(m.receita_por_cliente(f)))
    c[5].metric("Cancelamento", f"{m.taxa_cancelamento(f):.2f}%".replace(".", ","))

    # Indicadores de retenção e perdas em destaque abaixo da linha principal
    st.write("")
    d1, d2 = st.columns(2, gap="small")
    d1.metric(
        "Taxa de recompra",
        f"{m.taxa_recompra(f):.2f}%".replace(".", ","),
        help="Percentual de clientes com 2 ou mais pedidos concluídos.",
    )
    d2.metric(
        "Receita perdida (cancelamentos)",
        reais(m.receita_perdida(f)),
        help="Soma do valor dos pedidos com status cancelado.",
    )

    st.write("")
    esq, dir_ = st.columns(2)
    fig_mensal = px.line(
        m.receita_mensal(f), x="mes", y="revenue", markers=True,
        title="Receita por mês", labels={"mes": "Mês", "revenue": "R$"},
    )
    fig_mensal.update_traces(
        line={"color": COR_PRIMARIA, "width": 3, "shape": "spline"},
        marker={"color": "#FFFFFF", "size": 8, "line": {"color": COR_PRIMARIA, "width": 2.5}},
        fill="tozeroy",
        fillcolor="rgba(232, 160, 191, 0.22)",
    )
    esq.plotly_chart(estilizar_grafico(fig_mensal), width="stretch")

    fig_cidades = px.bar(
        m.top_cidades(f), x="city", y="revenue", color="revenue",
        color_continuous_scale=ESCALA_ROSA,
        title="Top 5 cidades", labels={"city": "Cidade", "revenue": "R$"},
    )
    fig_cidades.update_traces(marker_line_width=0)
    dir_.plotly_chart(estilizar_grafico(fig_cidades), width="stretch")

    st.write("")
    esq2, dir2 = st.columns(2)

    matriz = (m.receita_categoria_mensal(f)
              .pivot(index="category", columns="mes", values="revenue")
              .fillna(0))
    fig_calor = px.imshow(
        matriz,
        aspect="auto",
        color_continuous_scale=ESCALA_ROSA,
        title="Mapa de calor: Categoria × Mês",
        labels={"x": "Mês", "y": "Categoria", "color": "R$"},
    )
    fig_calor.update_traces(hovertemplate="Categoria: %{y}<br>Mês: %{x}<br>Receita: R$ %{z:,.2f}<extra></extra>")
    esq2.plotly_chart(estilizar_grafico(fig_calor), width="stretch")

    produtos = m.top_produtos(f, limite=10).sort_values("revenue", ascending=True)
    fig_produtos = px.bar(
        produtos, x="revenue", y="product", orientation="h",
        color="revenue", color_continuous_scale=ESCALA_ROSA,
        title="Top produtos (receita)",
        labels={"product": "Produto", "revenue": "R$", "quantity": "Unidades"},
        hover_data={"quantity": True, "revenue": ":.2f"},
    )
    fig_produtos.update_traces(marker_line_width=0)
    dir2.plotly_chart(estilizar_grafico(fig_produtos), width="stretch")

    st.write("")
    seg = m.segmentacao_clientes(f)
    cores_segmento = {
        "Única compra": "#F2B8CE",
        "Recorrente (2–3)": "#D46A92",
        "Fiel (4+)": "#9B72CF",
    }
    esq3, dir3 = st.columns(2)
    fig_seg_clientes = px.pie(
        seg, names="segmento", values="clientes", hole=0.58,
        color="segmento", color_discrete_map=cores_segmento,
        category_orders={"segmento": ["Única compra", "Recorrente (2–3)", "Fiel (4+)"]},
        title="Segmentação de clientes (frequência)",
    )
    fig_seg_clientes.update_traces(
        textinfo="percent+label",
        hovertemplate="%{label}<br>Clientes: %{value} (%{percent})<extra></extra>",
    )
    fig_seg_clientes = estilizar_grafico(fig_seg_clientes)
    fig_seg_clientes.update_layout(showlegend=False)
    esq3.plotly_chart(fig_seg_clientes, width="stretch")

    fig_seg_receita = px.bar(
        seg, x="segmento", y="receita",
        color="segmento", color_discrete_map=cores_segmento,
        category_orders={"segmento": ["Única compra", "Recorrente (2–3)", "Fiel (4+)"]},
        title="Receita por segmento de cliente",
        labels={"segmento": "Segmento", "receita": "R$"},
    )
    fig_seg_receita.update_traces(marker_line_width=0)
    fig_seg_receita = estilizar_grafico(fig_seg_receita)
    fig_seg_receita.update_layout(showlegend=False)
    dir3.plotly_chart(fig_seg_receita, width="stretch")
else:
    st.title("Converse com seus dados")
    st.caption("Faça perguntas em linguagem natural e receba números calculados com precisão.")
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
