"""Limpeza da planilha com pandas."""
import subprocess
import sys
from pathlib import Path

import pandas as pd

PASTA = Path(__file__).resolve().parents[1] / "data"
BRUTO = PASTA / "sales.csv"
LIMPO = PASTA / "sales_limpo.csv"


def converter_datas(serie: pd.Series) -> pd.Series:
    iso = pd.to_datetime(serie, format="%Y-%m-%d", errors="coerce")
    br = pd.to_datetime(serie, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(br)


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["order_date"] = converter_datas(df["order_date"])
    df["status"] = (df["status"].str.strip().str.lower()
                    .replace({"concluido": "concluído"}))
    df = df.dropna(subset=["order_id", "order_date", "quantity", "unit_price"])
    df = df.drop_duplicates(subset="order_id")
    df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
    return df.reset_index(drop=True)


def preparar(origem=BRUTO, destino=LIMPO) -> pd.DataFrame:
    """Limpa o bruto e salva com ; e vírgula decimal (Excel em PT-BR abre direto)."""
    if origem == BRUTO and not BRUTO.exists():
        gerador = PASTA.parent / "scripts" / "gerar_vendas.py"
        subprocess.run([sys.executable, str(gerador)], check=True)
    limpar(pd.read_csv(origem)).to_csv(destino, sep=";", decimal=",", index=False)
    return carregar(destino)


def carregar(caminho=LIMPO) -> pd.DataFrame:
    return pd.read_csv(caminho, sep=";", decimal=",", parse_dates=["order_date"])
