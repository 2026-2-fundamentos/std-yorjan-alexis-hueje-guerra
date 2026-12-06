import json
import re
from pathlib import Path

import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv.gz"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "data_quality_report.json"
COLUMNAS_REQUERIDAS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]


def main():
    df = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    df.columns = [
        str(col).replace("\ufeff", "").strip().lower().replace(" ", "_")
        for col in df.columns
    ]

    columnas_archivo = set(df.columns)
    requeridas = set(COLUMNAS_REQUERIDAS)

    faltantes = {
        columna: int(
            df[columna].astype(str).str.strip().str.upper().isin(["", "N/A"]).sum()
        )
        for columna in df.columns
        if columna in requeridas
    }
    for columna in COLUMNAS_REQUERIDAS:
        faltantes.setdefault(columna, 0)

    supplier_id = df["supplier_id"].astype(str).str.strip()
    duplicados_id = supplier_id.ne("") & supplier_id.duplicated(keep=False)

    correos = df["contact_email"].astype(str).str.strip()
    validos = correos.str.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", na=False)

    unidades = pd.to_numeric(df["units"].replace({"": pd.NA, "N/A": pd.NA}), errors="coerce")
    unidades_invalidas = unidades.notna() & ((unidades <= 0) | (unidades % 1 != 0))

    reporte = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_required_columns": sorted(requeridas - columnas_archivo),
        "unexpected_columns": sorted(columnas_archivo - requeridas),
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": int(duplicados_id.sum()),
        "missing_value_count_by_column": {
            columna: faltantes[columna] for columna in COLUMNAS_REQUERIDAS
        },
        "invalid_email_count": int((~validos).sum()),
        "invalid_unit_count": int(unidades_invalidas.sum()),
        "country_values": sorted(df["country"].unique().tolist()),
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(reporte, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return reporte
