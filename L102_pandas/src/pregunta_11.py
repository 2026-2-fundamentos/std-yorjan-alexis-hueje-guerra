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


def pregunta_11():
    df = cargar_tbl1()
    resultado = df.groupby("c0")["c4"].apply(lambda valores: ",".join(sorted(set(valores))))
    return resultado.reset_index()
