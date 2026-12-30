import json
import unittest

import pandas as pd

from datapilot import metricas as m
from datapilot.chat import responder
from datapilot.dados import limpar
from datapilot.ferramentas import executar

BRUTO = pd.DataFrame({
    "order_id": [1, 2, 2, 3],
    "order_date": ["2025-01-10", "05/02/2025", "05/02/2025", "2025-02-20"],
    "customer_id": [1, 1, 1, 2],
    "city": ["Recife", "Curitiba", "Curitiba", "Recife"],
    "category": ["Livros", "Casa", "Casa", "Livros"],
    "quantity": [2, 1, 1, 1],
    "unit_price": [50.0, 30.0, 30.0, 99.0],
    "status": ["CONCLUIDO", "concluído ", "concluído ", "Cancelado"],
})


class Testes(unittest.TestCase):
    def setUp(self):
        self.df = limpar(BRUTO)

    def test_limpeza(self):
        self.assertEqual(len(self.df), 3)
        self.assertEqual(self.df["order_date"].iloc[1].month, 2)

    def test_metricas(self):
        self.assertEqual(m.receita_total(self.df), 130.0)
        self.assertEqual(m.ticket_medio(self.df), 65.0)
        self.assertEqual(m.receita_por_cliente(self.df), 130.0)
        self.assertEqual(m.taxa_cancelamento(self.df), 33.33)

    def test_filtro_e_erros(self):
        self.assertEqual(executar(self.df, "receita_total", {"inicio": "2025-02-01"}),
                         {"resultado": 30.0})
        self.assertIn("erro", executar(self.df, "receita_total", {"inicio": "ontem"}))
        self.assertIn("erro", executar(self.df, "apagar_tudo", {}))

    def test_ciclo_do_chat(self):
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
