"""Gera data/sales.csv (dados fictícios, com sujeira de propósito)."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

CATALOGO = {
    "Eletrônicos": [("Fone Bluetooth", 149.9), ("Teclado", 119.0), ("Monitor", 899.0)],
    "Casa": [("Cafeteira", 189.9), ("Luminária", 79.9), ("Jogo de panelas", 259.0)],
    "Moda": [("Tênis", 229.9), ("Camiseta", 49.9), ("Mochila", 139.9)],
    "Livros": [("Livro de Python", 89.0), ("Livro de SQL", 72.0)],
}
CIDADES = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba",
           "Recife", "Salvador", "Porto Alegre", "Fortaleza"]
STATUS = ["concluído"] * 16 + ["Concluído ", "CONCLUIDO", "cancelado", "Cancelado", "pendente"]


def gerar(total=2000, seed=42):
    r = random.Random(seed)
    linhas = []
    for i in range(1, total + 1):
        categoria = r.choice(list(CATALOGO))
        produto, preco = r.choice(CATALOGO[categoria])
        dia = date(2025, 1, 1) + timedelta(days=r.randrange(365))
        # metade das datas vem no padrão BR, pra ter o que limpar
        texto_data = dia.isoformat() if r.random() < 0.5 else dia.strftime("%d/%m/%Y")
        linhas.append([i, texto_data, r.randrange(1, 401), r.choice(CIDADES),
                       categoria, produto, r.choice([1, 1, 1, 2, 3]), preco, r.choice(STATUS)])
    linhas += r.sample(linhas, 40)  # duplicados
    return linhas


if __name__ == "__main__":
    destino = Path(__file__).resolve().parents[1] / "data" / "sales.csv"
    destino.parent.mkdir(exist_ok=True)
    with destino.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "order_date", "customer_id", "city", "category",
                    "product", "quantity", "unit_price", "status"])
        w.writerows(gerar())
    print(f"Gerado: {destino}")
