# MetricChat

Painel de vendas em Python com assistente conversacional em português. Você faz perguntas em linguagem natural, o modelo escolhe a função adequada via *function calling* e o `pandas` executa o cálculo.

> **Regra principal:** o Python calcula, a IA apenas explica. Todo número retornado no chat vem de uma ferramenta executada sobre os dados reais.

Projeto desenvolvido para o desafio da **DIO** (formação Santander — Dados com Python e IA).

## Funcionalidades

- **Painel de vendas interativo (Streamlit + Plotly):**
  - Filtro por categoria (`Todas` ou categoria específica).
  - Indicadores principais em uma linha: Receita total, Pedidos, Ticket médio, Clientes únicos, Receita por cliente e Cancelamento.
  - Indicadores de retenção e perdas: Taxa de recompra e Receita perdida com cancelamentos.
  - Resumo executivo automático em destaque (gerado 100% em Python, sem chamadas à IA).
  - Gráfico de linha com a evolução da **receita mensal**.
  - Gráfico de barras com o **Top 5 cidades** em receita.
  - Mapa de calor **Categoria × Mês** (sazonalidade).
  - Gráfico de barras horizontais com o **Top produtos** em receita e unidades vendidas.
  - **Segmentação de clientes por frequência** (*Única compra*, *Recorrente 2–3* e *Fiel 4+*) em gráfico de rosca e barras de receita.
- **Conversar com os dados (OpenRouter + Function Calling):**
  - Integração direta com a API do OpenRouter via `requests` (sem frameworks de agente).
  - Loop de até 5 rodadas de chamadas de ferramentas por pergunta, exibindo na interface quais ferramentas foram utilizadas.
  - Histórico da conversa mantido na sessão do Streamlit.
  - Sem `OPENROUTER_API_KEY` configurada, o painel continua funcionando normalmente e apenas o chat fica desabilitado.
- **Geração e limpeza automática de dados:**
  - Na primeira execução, se `data/sales.csv` não existir, o app executa `scripts/gerar_vendas.py` automaticamente.
  - Trata inconsistências e exporta `data/sales_limpo.csv` no formato brasileiro (`;` como separador e `,` como decimal), pronto para abrir no Excel em PT-BR.

## Como funciona

```mermaid
flowchart LR
    U["Usuário (Streamlit)"] --> P["Painel de vendas"]
    U --> C["Chat (metricchat/chat.py)"]
    C -->|"messages + tool schemas"| OR["OpenRouter API"]
    OR -->|"tool_calls"| F["Executor (metricchat/ferramentas.py)"]
    F --> M["Métricas (metricchat/metricas.py)"]
    P --> M
    M --> D["Dados limpos (data/sales_limpo.csv)"]
    F -->|"resultado ou erro JSON"| C
```

1. `metricchat/dados.py` gera (se necessário), limpa e carrega os dados em cache (`@st.cache_data`).
2. `metricchat/chat.py` envia o histórico e as definições das ferramentas para o OpenRouter.
3. Quando o modelo solicita uma ou mais ferramentas, `metricchat/ferramentas.py` valida os parâmetros, aplica filtros e chama `metricchat/metricas.py`.
4. Erros de ferramenta desconhecida, parâmetros inválidos ou JSON malformado são retornados como mensagem de erro ao modelo sem derrubar a aplicação.

## Ferramentas disponíveis para a IA

| Ferramenta              | Descrição                                             | Parâmetros opcionais                                                                |
| ----------------------- | ------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `receita_total`       | Receita total (R$) dos pedidos concluídos              | `categoria`, `inicio`, `fim`                                                   |
| `total_pedidos`       | Quantidade de pedidos concluídos                       | `categoria`, `inicio`, `fim`                                                   |
| `ticket_medio`        | Valor médio (R$) por pedido concluído                 | `categoria`, `inicio`, `fim`                                                   |
| `clientes_unicos`     | Quantidade de clientes distintos que concluíram compra | `categoria`, `inicio`, `fim`                                                   |
| `receita_por_cliente` | Receita média (R$) por cliente                         | `categoria`, `inicio`, `fim`                                                   |
| `taxa_cancelamento`        | Percentual de pedidos cancelados                                     | `categoria`, `inicio`, `fim`                                            |
| `receita_perdida`          | Receita (R$) perdida com pedidos cancelados                          | `categoria`, `inicio`, `fim`                                            |
| `taxa_recompra`            | Percentual de clientes com 2+ pedidos concluídos                     | `categoria`, `inicio`, `fim`                                            |
| `receita_mensal`           | Receita mês a mês (`YYYY-MM`)                                        | `categoria`, `inicio`, `fim`                                            |
| `receita_categoria_mensal` | Receita concluída por categoria e mês (`YYYY-MM`)                    | `categoria`, `inicio`, `fim`                                            |
| `top_cidades`              | Cidades com maior receita (R$)                                       | `categoria`, `inicio`, `fim`, `limite` (padrão `5`, entre `1` e `20`)   |
| `top_produtos`             | Produtos com maior receita (R$) e unidades vendidas                  | `categoria`, `inicio`, `fim`, `limite` (padrão `10`, entre `1` e `20`)  |
| `segmentacao_clientes`     | Clientes e receita por faixa de frequência (Única, Recorrente, Fiel) | `categoria`, `inicio`, `fim`                                            |
| `resumo_executivo`         | Destaques do período (melhor mês, produto/cidade líder e perdas)     | `categoria`, `inicio`, `fim`                                            |

- `categoria`: nome da categoria (comparação *case-insensitive*, ex.: `Livros`).
- `inicio` e `fim`: datas no formato `AAAA-MM-DD` (período dos dados fictícios: `2025-01-01` a `2025-12-31`).

## Dados fictícios e regras de negócio

O script `scripts/gerar_vendas.py` gera `data/sales.csv` com semente fixa (`seed=42`): **2.000 pedidos** ao longo de 2025 distribuídos em 4 categorias (`Eletrônicos`, `Casa`, `Moda`, `Livros`) e 8 cidades brasileiras, com problemas propositais para exercitar a limpeza:

- Datas misturando formato ISO (`YYYY-MM-DD`) e brasileiro (`DD/MM/YYYY`).
- Status com variações de caixa, espaços extras e ausência de acento (`concluído`, `Concluído `, `CONCLUIDO`, `cancelado`, `Cancelado`, `pendente`).
- 40 pedidos duplicados.

O módulo `metricchat/dados.py` realiza:

- Conversão unificada de datas (`YYYY-MM-DD` e `DD/MM/YYYY`).
- Padronização de `status` (trim, minúsculas e `concluido` → `concluído`).
- Remoção de registros com `order_id`, `order_date`, `quantity` ou `unit_price` nulos.
- Remoção de duplicados por `order_id`.
- Cálculo da coluna `revenue = round(quantity * unit_price, 2)`.

> **Regra de cálculo:** todas as métricas de receita, volume, ticket, clientes, recompra, evolução mensal, sazonalidade e rankings consideram apenas pedidos com `status == "concluído"`. As únicas exceções são `taxa_cancelamento` e `receita_perdida`, que avaliam pedidos cancelados.

## Estrutura do projeto

```text
projeto-dio/
├── app.py                   # Interface Streamlit (Painel e Chat)
├── metricchat/
│   ├── __init__.py
│   ├── chat.py              # Integração com OpenRouter e loop de function calling
│   ├── dados.py             # Limpeza, geração sob demanda e leitura dos CSVs
│   ├── ferramentas.py       # Schemas JSON e execução segura das ferramentas
│   └── metricas.py          # Filtros e funções de cálculo de negócio
├── scripts/
│   └── gerar_vendas.py      # Gerador da base fictícia data/sales.csv
├── tests/
│   ├── __init__.py
│   └── test_metricchat.py    # Testes unitários (limpeza, métricas, erros e chat)
├── .env.example             # Modelo das variáveis de ambiente
├── requirements.txt         # Dependências Python
└── README.md
```

*(A pasta `data/` e o arquivo `.env` são gerados localmente e estão no `.gitignore`.)*

## Como executar

1. **Clone o repositório e acesse a pasta:**

   ```bash
   git clone https://github.com/manuellathomazini/projeto-dio
   cd projeto-dio
   ```
2. **Crie e ative o ambiente virtual:**

   ```bash
   python -m venv .venv
   # Windows
   .venv/Scripts/activate
   # Linux/Mac
   source .venv/bin/activate
   ```
3. **Instale as dependências:**

   ```bash
   pip install -r requirements.txt
   ```
4. **Configure as variáveis de ambiente:**

   ```bash
   # Windows
   copy .env.example .env
   # Linux/Mac
   cp .env.example .env
   ```

   Edite o `.env` com sua chave do [OpenRouter](https://openrouter.ai/keys):

   | Variável              | Descrição                                                 | Padrão             |
   | ---------------------- | ----------------------------------------------------------- | ------------------- |
   | `OPENROUTER_API_KEY` | Chave da API do OpenRouter (necessária apenas para o chat) | *(vazio)*         |
   | `OPENROUTER_MODEL`   | Modelo utilizado nas chamadas ao OpenRouter                 | `openrouter/free` |
5. **Inicie a aplicação:**

   ```bash
   streamlit run app.py
   ```

   Para gerar apenas a base fictícia manualmente (opcional, pois o app já faz isso automaticamente):

   ```bash
   python scripts/gerar_vendas.py
   ```

## Testes

Os testes usam `unittest` (biblioteca padrão do Python) e não dependem de acesso à API do OpenRouter:

```bash
python -m unittest -v
```

Eles validam:

- Limpeza de datas, duplicados e padronização de status.
- Cálculos de receita total, ticket médio, receita por cliente e taxa de cancelamento.
- Filtros por período e tratamento de erro para parâmetros inválidos ou ferramentas desconhecidas.
- Ciclo completo de *function calling* em `responder()` com chamadas simuladas.

## Tecnologias

- [Python](https://www.python.org/)
- [Streamlit](https://streamlit.io/) (`>=1.49,<2`)
- [Pandas](https://pandas.pydata.org/) (`>=2.2,<4`)
- [Plotly](https://plotly.com/python/) (`>=5.24,<7`)
- [Requests](https://requests.readthedocs.io/) (`>=2.31,<3`)
- [python-dotenv](https://github.com/theskumar/python-dotenv) (`>=1,<2`)
- [OpenRouter API](https://openrouter.ai/)
