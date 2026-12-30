"""Definição dos schemas JSON e execução segura das ferramentas expostas ao modelo."""
from metricchat import metricas as m

# Parâmetros de filtro compartilhados por todas as ferramentas
FILTROS = {
    "categoria": {"type": "string", "description": "Categoria, ex.: Livros. Omita para todas."},
    "inicio": {"type": "string", "description": "Data inicial AAAA-MM-DD."},
    "fim": {"type": "string", "description": "Data final AAAA-MM-DD."},
}

# Mapeamento nome -> (função de cálculo, descrição enviada ao modelo)
FERRAMENTAS = {
    "receita_total": (m.receita_total, "Receita total em reais dos pedidos concluídos."),
    "total_pedidos": (m.total_pedidos, "Quantidade de pedidos concluídos."),
    "ticket_medio": (m.ticket_medio, "Valor médio por PEDIDO em reais."),
    "clientes_unicos": (m.clientes_unicos, "Quantidade de clientes diferentes que compraram."),
    "receita_por_cliente": (m.receita_por_cliente, "Receita média por CLIENTE em reais."),
    "taxa_cancelamento": (m.taxa_cancelamento, "Percentual de pedidos cancelados."),
    "receita_mensal": (m.receita_mensal, "Receita de cada mês. Use para evolução ou melhor/pior mês."),
    "top_cidades": (m.top_cidades, "Cidades que mais vendem, em reais."),
}


def schemas():
    """Gera a lista de definições no formato de function calling do OpenRouter/OpenAI."""
    lista = []
    for nome, (_, descricao) in FERRAMENTAS.items():
        props = dict(FILTROS)
        if nome == "top_cidades":
            props["limite"] = {"type": "integer", "description": "Quantas cidades (padrão 5)."}
        lista.append({"type": "function", "function": {
            "name": nome, "description": descricao,
            "parameters": {"type": "object", "properties": props}}})
    return lista


def executar(df, nome, args):
    """Executa a ferramenta solicitada, devolvendo erros como JSON em vez de lançar exceção."""
    if nome not in FERRAMENTAS:
        return {"erro": f"ferramenta desconhecida: {nome}"}
    args = dict(args or {})
    try:
        filtrado = m.filtrar(df, args.pop("categoria", None),
                             args.pop("inicio", None), args.pop("fim", None))
        extra = {"limite": args["limite"]} if nome == "top_cidades" and args.get("limite") else {}
        valor = FERRAMENTAS[nome][0](filtrado, **extra)
    except (ValueError, TypeError, AttributeError) as e:
        return {"erro": f"parâmetro inválido: {e}"}
    # Converte DataFrames em lista de dicionários para serialização JSON
    if hasattr(valor, "to_dict"):
        valor = valor.to_dict(orient="records")
    return {"resultado": valor}
