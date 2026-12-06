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


def pregunta_13():
    tabla0 = cargar_tbl0()
    tabla2 = cargar_tbl2()
    combinada = tabla0.merge(tabla2, on="c0")
    return combinada.groupby("c1")["c5b"].sum().sort_index()
