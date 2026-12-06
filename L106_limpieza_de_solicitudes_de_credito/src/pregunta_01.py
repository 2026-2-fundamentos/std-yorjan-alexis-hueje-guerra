import re
import unicodedata
from pathlib import Path

import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "solicitudes_de_credito.csv.gz"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "solicitudes_de_credito.csv"
COLUMNAS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]
COLUMNAS_TEXTO = ["sexo", "tipo_de_emprendimiento", "idea_negocio", "barrio", "línea_credito"]


def normalizar_texto(valor):
    if pd.isna(valor):
        return pd.NA

    texto = str(valor).lower().strip().replace("-", " ")
    texto = "".join(
        caracter
        for caracter in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(caracter)
    )
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


def limpiar_fechas(serie):
    fechas = pd.to_datetime(serie, format="%d/%m/%Y", errors="coerce")
    for formato in ["%Y-%m-%d", "%Y/%m/%d"]:
        fechas = fechas.fillna(pd.to_datetime(serie, format=formato, errors="coerce"))
    return fechas.dt.strftime("%Y-%m-%d")


def pregunta_01():
    df = pd.read_csv(INPUT_FILE, sep=";", dtype=str)
    df = df.drop(columns=["Unnamed: 0"])

    for columna in COLUMNAS_TEXTO:
        df[columna] = df[columna].apply(normalizar_texto)

    df["estrato"] = pd.to_numeric(df["estrato"].str.strip(), errors="coerce")
    df["comuna_ciudadano"] = pd.to_numeric(
        df["comuna_ciudadano"], errors="coerce"
    )
    df["fecha_de_beneficio"] = limpiar_fechas(df["fecha_de_beneficio"])
    df["monto_del_credito"] = pd.to_numeric(
        df["monto_del_credito"].str.replace(r"\.00$", "", regex=True).str.replace(r"[^0-9-]", "", regex=True),
        errors="coerce",
    )

    df = df.dropna(subset=[columna for columna in COLUMNAS if columna != "comuna_ciudadano"])
    df = df.drop_duplicates().reset_index(drop=True)

    df["estrato"] = df["estrato"].astype("int64")
    df["comuna_ciudadano"] = df["comuna_ciudadano"].astype("Int64")
    df["monto_del_credito"] = df["monto_del_credito"].astype("int64")
    df = df[COLUMNAS]

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, sep=";", index=False)
    return df
