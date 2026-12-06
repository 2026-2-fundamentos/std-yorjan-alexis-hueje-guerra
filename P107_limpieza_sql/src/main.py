
from pathlib import Path
import re

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "ventas.csv"

SUPPLIER_REPLACEMENTS = {
    "amazon web services colombia": "Amazon Web Services Colombia",
    "BANCOLOMBIA S.A.": "Bancolombia S.A.",
    "Cementos Argos SA": "Cementos Argos S.A.",
    "cementos argos s.a.": "Cementos Argos S.A.",
    "Corona SAS": "Corona S.A.S.",
    "Ecopetrol  S.A.": "Ecopetrol S.A.",
    "GOOGLE COLOMBIA LTDA.": "Google Colombia Ltda.",
    "Grupo  Éxito  S.A.": "Grupo Éxito S.A.",
    "IBM Colombia SAS.": "IBM Colombia S.A.S.",
    "ibm colombia s.a.s.": "IBM Colombia S.A.S.",
    "MICROSOFT COLOMBIA INC.": "Microsoft Colombia Inc.",
    "Nutresa SA": "Nutresa S.A.",
    "nutresa s.a.": "Nutresa S.A.",
    "oracle colombia ltda.": "Oracle Colombia Ltda.",
    "POSTOBÓN S.A.": "Postobon S.A.",
    "SAP Colombia SAS": "SAP Colombia S.A.S.",
    "Schneider  Electric": "Schneider Electric",
    "SIEMENS S.A.S.": "Siemens S.A.S.",
    "siemens s.a.s.": "Siemens S.A.S.",
    "Sura  S.A.": "Sura S.A.",
    "Telefónica  Colombia": "Telefónica Colombia",
}


COUNTRY_REPLACEMENTS = {
    "CO": "COL",
    "COLOMBIA": "COL",
    "Colombia": "COL",
    "colombia": "COL",
}

CITY_REPLACEMENTS = {
    "bogotá": "Bogotá",
    "BOGOTÁ": "Bogotá",
    "Medellin": "Medellín",
    "medellín": "Medellín",
    "MEDELLÍN": "Medellín",
}


def clean_column_names(df):
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df


def clean_supplier_column(df):
    df["supplier"] = df["supplier"].str.strip()
    df["supplier"] = df["supplier"].replace(SUPPLIER_REPLACEMENTS)
    return df



def clean_country_column(df):
    df["country"] = df["country"].astype("string").str.strip().str.upper()
    df["country"] = df["country"].replace({
        "CO": "COL",
        "COLOMBIA": "COL"
    })
    return df



def clean_city_column(df):
    df["city"] = df["city"].str.strip()
    df["city"] = df["city"].replace(CITY_REPLACEMENTS)
    return df


def clean_purchase_date_column(df):

    def convert_yyyy_s_mm_s_dd_to_yyyy_mm_dd(series):
        series = series.str.replace(
            r"(\d{4})/(\d{2})/(\d{2})", r"\1-\2-\3", regex=True
        )
        return series

    def convert_mmddyyyy_to_yyyy_mm_dd(series):
        def convert_date(match):
            g1, g2, g3 = match.groups()
            if int(g2) > 12:
                return f"{g3}-{g1}-{g2}"
            return f"{g3}-{g2}-{g1}"

        return series.str.replace(
            r"(\d{2})/(\d{2})/(\d{4})", convert_date, regex=True
        )

    def convert_dd_mm_yyyy_to_yyyy_mm_dd_separated_with_dots(series):
        return series.str.replace(
            r"(\d{2})\.(\d{2})\.(\d{4})", r"\3-\2-\1", regex=True
        )

    def convert_dd_mm_yy_to_yyyy_mm_dd_separated_with_hyphens(series):
        return series.str.replace(
            r"^(\d{2})-(\d{2})-(\d{2})$", r"20\3-\2-\1", regex=True
        )

    df["purchase_date"] = df["purchase_date"].str.strip()
    df["purchase_date"] = convert_yyyy_s_mm_s_dd_to_yyyy_mm_dd(
        df["purchase_date"]
    )
    df["purchase_date"] = convert_mmddyyyy_to_yyyy_mm_dd(
        df["purchase_date"]
    )
    df["purchase_date"] = convert_dd_mm_yyyy_to_yyyy_mm_dd_separated_with_dots(
        df["purchase_date"]
    )
    df["purchase_date"] = convert_dd_mm_yy_to_yyyy_mm_dd_separated_with_hyphens(
        df["purchase_date"]
    )

    return df


def convert_currency_to_integer(value):
    if pd.isna(value):
        return pd.NA

    valor = str(value).strip().upper()

    if not valor:
        return pd.NA

    valor = valor.replace("COP", "").replace("$", "").replace(" ", "")

    if valor.endswith("K"):
        numero = valor[:-1].replace(",", ".")
        return int(round(float(numero) * 1000))

    valor = re.sub(r"[.,]00$", "", valor)
    valor = re.sub(r"[.,]", "", valor)
    valor = re.sub(r"[^0-9-]", "", valor)

    if valor in ("", "-"):
        return pd.NA

    return int(valor)


def clean_amount_column(df):
    df["amount"] = df["amount"].apply(
        convert_currency_to_integer
    ).astype("Int64")

    return df


def clean_discount_column(df):

    def convert_discount(value):
        if pd.isna(value):
            return pd.NA

        descuento = str(value).strip().replace("%", "").replace(",", ".")

        if not descuento:
            return pd.NA

        descuento = float(descuento)

        if descuento > 1:
            descuento = descuento / 100

        return descuento

    df["discount"] = df["discount"].apply(convert_discount).astype("Float64")

    return df


def clean_weight_column(df):

    def convert_weight(value):
        if pd.isna(value):
            return pd.NA

        valor = str(value).strip().lower().replace(",", ".")

        match = re.fullmatch(r"([-+]?\d+(?:\.\d+)?)\s*(kg|g|ton)?", valor)

        if not match:
            return pd.NA

        peso = float(match.group(1))
        unidad = match.group(2) or "kg"

        if unidad == "g":
            peso = peso / 1000
        elif unidad == "ton":
            peso = peso * 1000

        return peso

    df["weight"] = df["weight"].apply(convert_weight).astype("Float64")

    return df


def clean_units_column(df):
    df["units"] = pd.to_numeric(df["units"], errors="coerce").astype("Int64")

    return df


def clean_unit_price_column(df):
    df["unit_price"] = df["unit_price"].apply(
        convert_currency_to_integer
    ).astype("Int64")

    return df


def clean_contact_email_column(df):
    df["contact_email"] = (
        df["contact_email"]
        .astype("string")
        .str.strip()
        .str.lower()
        .replace({
            "sin correo": pd.NA,
            "": pd.NA
        })
    )

    return df


def main():
    df = pd.read_csv(INPUT_FILE, dtype={" Supplier ID ": "string"})

    df = clean_column_names(df)
    df = clean_supplier_column(df)
    df = clean_country_column(df)
    df = clean_city_column(df)
    df = clean_purchase_date_column(df)
    df = clean_amount_column(df)
    df = clean_discount_column(df)
    df = clean_weight_column(df)
    df = clean_units_column(df)
    df = clean_unit_price_column(df)
    df = clean_contact_email_column(df)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)


if __name__ == "__main__":
    main()

