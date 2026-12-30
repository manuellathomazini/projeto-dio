"""Testes unitários de limpeza, métricas, ferramentas e fluxo de chat do MetricChat."""
import json
import unittest

import pandas as pd

from metricchat import metricas as m
from metricchat.chat import responder
from metricchat.dados import limpar
from metricchat.ferramentas import executar

# Base mínima com datas mistas, registro duplicado e variações de status
BRUTO = pd.DataFrame({
    "order_id": [1, 2, 2, 3],
    "order_date": ["2025-01-10", "05/02/2025", "05/02/2025", "2025-02-20"],
    "customer_id": [1, 1, 1, 2],
    "city": ["Recife", "Curitiba", "Curitiba", "Recife"],
    "category": ["Livros", "Casa", "Casa", "Livros"],
    "product": ["Livro de Python", "Luminária", "Luminária", "Livro de SQL"],
    "quantity": [2, 1, 1, 1],
    "unit_price": [50.0, 30.0, 30.0, 99.0],
    "status": ["CONCLUIDO", "concluído ", "concluído ", "Cancelado"],
})


class Testes(unittest.TestCase):
    def setUp(self):
        self.df = limpar(BRUTO)

    def test_limpeza(self):
        """Remove duplicados e interpreta datas brasileiras corretamente."""
        self.assertEqual(len(self.df), 3)
        self.assertEqual(self.df["order_date"].iloc[1].month, 2)

    def test_metricas(self):
        """Valida receita, ticket, clientes, cancelamento, recompra e receita perdida."""
        self.assertEqual(m.receita_total(self.df), 130.0)
        self.assertEqual(m.ticket_medio(self.df), 65.0)
        self.assertEqual(m.receita_por_cliente(self.df), 130.0)
        self.assertEqual(m.taxa_cancelamento(self.df), 33.33)
        self.assertEqual(m.taxa_recompra(self.df), 100.0)
        self.assertEqual(m.receita_perdida(self.df), 99.0)

    def test_produtos_e_sazonalidade(self):
        """Valida ranking de produtos e agregação mensal por categoria."""
        produtos = m.top_produtos(self.df, limite=5)
        self.assertEqual(produtos.iloc[0]["product"], "Livro de Python")
        self.assertEqual(produtos.iloc[0]["revenue"], 100.0)
        self.assertEqual(produtos.iloc[0]["quantity"], 2)
        sazonal = m.receita_categoria_mensal(self.df)
        self.assertEqual(len(sazonal), 2)
        self.assertEqual(executar(self.df, "taxa_recompra", {}), {"resultado": 100.0})
        self.assertEqual(executar(self.df, "receita_perdida", {}), {"resultado": 99.0})
        self.assertEqual(len(executar(self.df, "top_produtos", {"limite": 1})["resultado"]), 1)
        self.assertEqual(len(executar(self.df, "receita_categoria_mensal", {})["resultado"]), 2)

    def test_segmentacao_e_resumo(self):
        """Valida segmentação por frequência e geração do resumo executivo em Python."""
        seg = m.segmentacao_clientes(self.df)
        self.assertEqual(list(seg["segmento"]), ["Única compra", "Recorrente (2–3)", "Fiel (4+)"])
        recorrente = seg.loc[seg["segmento"] == "Recorrente (2–3)"].iloc[0]
        self.assertEqual(int(recorrente["clientes"]), 1)
        self.assertEqual(float(recorrente["receita"]), 130.0)
        resumo = m.resumo_executivo(self.df)
        self.assertEqual(resumo["melhor_mes"], "2025-01")
        self.assertEqual(resumo["top_produto"], "Livro de Python")
        self.assertEqual(resumo["receita_perdida"], 99.0)
        self.assertEqual(executar(self.df, "resumo_executivo", {})["resultado"]["melhor_mes"], "2025-01")
        self.assertEqual(len(executar(self.df, "segmentacao_clientes", {})["resultado"]), 3)

    def test_filtro_e_erros(self):
        """Garante filtro por data e retorno de erro para data inválida ou ferramenta inexistente."""
        self.assertEqual(executar(self.df, "receita_total", {"inicio": "2025-02-01"}),
                         {"resultado": 30.0})
        self.assertIn("erro", executar(self.df, "receita_total", {"inicio": "ontem"}))
        self.assertIn("erro", executar(self.df, "apagar_tudo", {}))

    def test_ciclo_do_chat(self):
        """Simula uma rodada de function calling até a resposta final do assistente."""
        fila = [
            {"role": "assistant", "tool_calls": [{"id": "a", "type": "function", "function": {
                "name": "receita_total", "arguments": '{"categoria": "livros"}'}}]},
            {"role": "assistant", "content": "R$ 100,00"},
        ]
        vistas = []

        def falso(mensagens):
            vistas.append(list(mensagens))
            return fila.pop(0)

        texto, usadas = responder(self.df, [{"role": "user", "content": "?"}], pedir=falso)
        self.assertEqual((texto, usadas), ("R$ 100,00", ["receita_total"]))
        self.assertEqual(json.loads(vistas[1][-1]["content"]), {"resultado": 100.0})


if __name__ == "__main__":
    unittest.main()
