from pathlib import Path

import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"


def cargar_tbl0():
    return pd.read_csv(DATA_DIR / "tbl0.tsv", sep="\t")


def cargar_tbl1():
    return pd.read_csv(DATA_DIR / "tbl1.tsv", sep="\t")


def cargar_tbl2():
    return pd.read_csv(DATA_DIR / "tbl2.tsv", sep="\t")


def pregunta_12():
    df = cargar_tbl2()
    df["par"] = df["c5a"].astype(str) + ":" + df["c5b"].astype(str)
    resultado = df.groupby("c0")["par"].apply(lambda valores: ",".join(sorted(valores)))
    return resultado.reset_index(name="c5")
