"""Geração sob demanda, limpeza e carregamento da base de vendas."""
import subprocess
import sys
from pathlib import Path

import pandas as pd

PASTA = Path(__file__).resolve().parents[1] / "data"
BRUTO = PASTA / "sales.csv"
LIMPO = PASTA / "sales_limpo.csv"


def converter_datas(serie: pd.Series) -> pd.Series:
    """Converte uma série que mistura datas ISO (AAAA-MM-DD) e brasileiras (DD/MM/AAAA)."""
    iso = pd.to_datetime(serie, format="%Y-%m-%d", errors="coerce")
    br = pd.to_datetime(serie, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(br)


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    """Padroniza datas e status, remove nulos/duplicados e calcula a coluna revenue."""
    df = df.copy()
    df["order_date"] = converter_datas(df["order_date"])
    df["status"] = (df["status"].str.strip().str.lower()
                    .replace({"concluido": "concluído"}))
    df = df.dropna(subset=["order_id", "order_date", "quantity", "unit_price"])
    df = df.drop_duplicates(subset="order_id")
    df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
    return df.reset_index(drop=True)


def preparar(origem=BRUTO, destino=LIMPO) -> pd.DataFrame:
    """Gera a base fictícia se ausente, aplica a limpeza e salva em CSV padrão PT-BR (; e ,)."""
    if origem == BRUTO and not BRUTO.exists():
        gerador = PASTA.parent / "scripts" / "gerar_vendas.py"
        subprocess.run([sys.executable, str(gerador)], check=True)
    limpar(pd.read_csv(origem)).to_csv(destino, sep=";", decimal=",", index=False)
    return carregar(destino)


def carregar(caminho=LIMPO) -> pd.DataFrame:
    """Lê o CSV limpo (formato PT-BR) preservando order_date como datetime."""
    return pd.read_csv(caminho, sep=";", decimal=",", parse_dates=["order_date"])
