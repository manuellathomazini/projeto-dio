"""Uma função por pergunta de negócio. Receita só conta pedido concluído."""
import pandas as pd


def filtrar(df, categoria=None, inicio=None, fim=None):
    if categoria:
        df = df[df["category"].str.casefold() == categoria.casefold()]
    if inicio:
        df = df[df["order_date"] >= pd.to_datetime(inicio, format="%Y-%m-%d")]
    if fim:
        df = df[df["order_date"] <= pd.to_datetime(fim, format="%Y-%m-%d")]
    return df


def concluidos(df):
    return df[df["status"] == "concluído"]


def receita_total(df):
    return round(float(concluidos(df)["revenue"].sum()), 2)


def total_pedidos(df):
    return int(concluidos(df)["order_id"].nunique())


def ticket_medio(df):
    pedidos = total_pedidos(df)
    return round(receita_total(df) / pedidos, 2) if pedidos else 0.0


def clientes_unicos(df):
    return int(concluidos(df)["customer_id"].nunique())


def receita_por_cliente(df):
    clientes = clientes_unicos(df)
    return round(receita_total(df) / clientes, 2) if clientes else 0.0


def taxa_cancelamento(df):
    """Percentual sobre todos os pedidos (é a única que olha além dos concluídos)."""
    return round(float((df["status"] == "cancelado").mean() * 100), 2) if len(df) else 0.0


def receita_mensal(df):
    c = concluidos(df)
    return (c.groupby(c["order_date"].dt.strftime("%Y-%m").rename("mes"))["revenue"]
            .sum().round(2).reset_index())


def top_cidades(df, limite=5):
    limite = max(1, min(int(limite), 20))
    return (concluidos(df).groupby("city")["revenue"].sum().round(2)
            .nlargest(limite).reset_index())
