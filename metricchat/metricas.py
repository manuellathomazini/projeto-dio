"""Cálculos de métricas de negócio.

Por padrão, todas as métricas consideram apenas pedidos concluídos; as exceções são
`taxa_cancelamento` e `receita_perdida`, que avaliam pedidos cancelados.
"""
import pandas as pd


def filtrar(df, categoria=None, inicio=None, fim=None):
    """Filtra o DataFrame por categoria (sem diferenciar maiúsculas) e intervalo AAAA-MM-DD."""
    if categoria:
        df = df[df["category"].str.casefold() == categoria.casefold()]
    if inicio:
        df = df[df["order_date"] >= pd.to_datetime(inicio, format="%Y-%m-%d")]
    if fim:
        df = df[df["order_date"] <= pd.to_datetime(fim, format="%Y-%m-%d")]
    return df


def concluidos(df):
    """Retorna apenas os pedidos com status 'concluído'."""
    return df[df["status"] == "concluído"]


def receita_total(df):
    """Soma a receita (R$) dos pedidos concluídos."""
    return round(float(concluidos(df)["revenue"].sum()), 2)


def total_pedidos(df):
    """Conta a quantidade de pedidos concluídos únicos."""
    return int(concluidos(df)["order_id"].nunique())


def ticket_medio(df):
    """Calcula o valor médio (R$) por pedido concluído (0.0 se não houver pedidos)."""
    pedidos = total_pedidos(df)
    return round(receita_total(df) / pedidos, 2) if pedidos else 0.0


def clientes_unicos(df):
    """Conta clientes distintos que realizaram ao menos um pedido concluído."""
    return int(concluidos(df)["customer_id"].nunique())


def receita_por_cliente(df):
    """Calcula a receita média (R$) por cliente único (0.0 se não houver clientes)."""
    clientes = clientes_unicos(df)
    return round(receita_total(df) / clientes, 2) if clientes else 0.0


def taxa_cancelamento(df):
    """Percentual de pedidos cancelados sobre o total filtrado (inclui todos os status)."""
    return round(float((df["status"] == "cancelado").mean() * 100), 2) if len(df) else 0.0


def receita_mensal(df):
    """Agrupa a receita concluída por mês no formato AAAA-MM."""
    c = concluidos(df)
    return (c.groupby(c["order_date"].dt.strftime("%Y-%m").rename("mes"))["revenue"]
            .sum().round(2).reset_index())


def top_cidades(df, limite=5):
    """Lista as cidades com maior receita concluída, com limite restrito ao intervalo [1, 20]."""
    limite = max(1, min(int(limite), 20))
    return (concluidos(df).groupby("city")["revenue"].sum().round(2)
            .nlargest(limite).reset_index())


def taxa_recompra(df):
    """Percentual de clientes com 2 ou mais pedidos concluídos distintos."""
    c = concluidos(df)
    if c.empty:
        return 0.0
    pedidos_por_cliente = c.groupby("customer_id")["order_id"].nunique()
    return round(float((pedidos_por_cliente >= 2).mean() * 100), 2)


def receita_perdida(df):
    """Soma a receita (R$) dos pedidos cancelados (exceção à regra de apenas concluídos)."""
    return round(float(df.loc[df["status"] == "cancelado", "revenue"].sum()), 2)


def top_produtos(df, limite=10):
    """Lista os produtos com maior receita concluída, incluindo total de unidades vendidas."""
    limite = max(1, min(int(limite), 20))
    c = concluidos(df)
    resumo = (c.groupby("product", as_index=False)
              .agg(revenue=("revenue", "sum"), quantity=("quantity", "sum")))
    resumo["revenue"] = resumo["revenue"].round(2)
    return resumo.sort_values("revenue", ascending=False).head(limite).reset_index(drop=True)


def receita_categoria_mensal(df):
    """Agrupa a receita concluída por categoria e mês (AAAA-MM) para análise de sazonalidade."""
    c = concluidos(df)
    return (c.assign(mes=c["order_date"].dt.strftime("%Y-%m"))
            .groupby(["category", "mes"], as_index=False)["revenue"].sum()
            .assign(revenue=lambda d: d["revenue"].round(2))
            .sort_values(["category", "mes"]).reset_index(drop=True))
