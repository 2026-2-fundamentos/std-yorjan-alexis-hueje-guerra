import json
from pathlib import Path

import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "insurance.csv.gz"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"
REPORT_FILE = SUBMISSION_DIR / "privacy_report.json"
PUBLISHED_FILE = SUBMISSION_DIR / "insurance_published.csv"


def agrupar_edad(edad):
    if edad < 30:
        return "18-29"
    if edad < 40:
        return "30-39"
    if edad < 50:
        return "40-49"
    return "50-64"


def agrupar_imc(imc):
    if imc < 18.5:
        return "bajo peso"
    if imc < 25:
        return "normal"
    if imc < 30:
        return "sobrepeso"
    return "obesidad"


def agrupar_hijos(cantidad):
    if cantidad == 0:
        return "0"
    if cantidad <= 2:
        return "1-2"
    return "3+"


def evaluar_esquema(df, columnas):
    tamanos = df.groupby(columnas, dropna=False).size()
    publicadas = tamanos[tamanos >= 5]
    clases_sin_diversidad = 0
    registros_sin_diversidad = 0

    for clave in publicadas.index:
        if not isinstance(clave, tuple):
            clave = (clave,)
        mascara = pd.Series(True, index=df.index)
        for columna, valor in zip(columnas, clave):
            mascara &= df[columna].eq(valor)
        fumadores = df.loc[mascara, "smoker"].nunique()
        if fumadores == 1:
            clases_sin_diversidad += 1
            registros_sin_diversidad += int(mascara.sum())

    suprimidos = int(tamanos[tamanos < 5].sum())
    return {
        "quasi_identifiers": columnas,
        "equivalence_classes": int(len(tamanos)),
        "k_before_suppression": int(tamanos.min()),
        "suppressed_records": suprimidos,
        "published_records": int(publicadas.sum()),
        "published_classes": int(len(publicadas)),
        "classes_without_smoker_diversity": clases_sin_diversidad,
        "records_without_smoker_diversity": registros_sin_diversidad,
    }


def pregunta_01():
    df = pd.read_csv(INPUT_FILE)
    originales = ["age", "sex", "bmi", "children", "region"]
    tamanos_originales = df.groupby(originales).size()

    df["age_group"] = df["age"].apply(agrupar_edad)
    df["bmi_group"] = df["bmi"].apply(agrupar_imc)
    df["children_group"] = df["children"].apply(agrupar_hijos)

    esquema_con_hijos = ["age_group", "sex", "bmi_group", "children_group", "region"]
    esquema_sin_hijos = ["age_group", "sex", "bmi_group", "region"]

    con_hijos = evaluar_esquema(df, esquema_con_hijos)
    sin_hijos = evaluar_esquema(df, esquema_sin_hijos)
    esquemas = {
        "with_children": con_hijos,
        "without_children": sin_hijos,
    }
    seleccionado = min(
        esquemas,
        key=lambda nombre: esquemas[nombre]["suppressed_records"],
    )
    columnas = esquemas[seleccionado]["quasi_identifiers"]

    tamanos_publicados = df.groupby(columnas, dropna=False).size()
    claves_validas = tamanos_publicados[tamanos_publicados >= 5].index
    if len(columnas) == 1:
        mascara = df[columnas[0]].isin(claves_validas)
    else:
        indice = pd.MultiIndex.from_frame(df[columnas])
        mascara = indice.isin(claves_validas)

    publicado = df.loc[mascara, columnas + ["smoker", "charges"]].copy()

    reporte = {
        "original_k": int(tamanos_originales.min()),
        "original_unique_records": int((tamanos_originales == 1).sum()),
        "schemes": esquemas,
        "selected_scheme": seleccionado,
        "mean_charges_original": float(df["charges"].mean()),
        "mean_charges_published": float(publicado["charges"].mean()),
        "smoker_rate_original": float(df["smoker"].eq("yes").mean()),
        "smoker_rate_published": float(publicado["smoker"].eq("yes").mean()),
    }

    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(json.dumps(reporte, indent=2), encoding="utf-8")
    publicado.to_csv(PUBLISHED_FILE, index=False)
    return reporte
