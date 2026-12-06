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


def pregunta_10():
    df = cargar_tbl0()
    resultado = df.groupby("c1")["c2"].apply(lambda valores: ":".join(map(str, sorted(valores))))
    return resultado.to_frame(name="c2").sort_index()
