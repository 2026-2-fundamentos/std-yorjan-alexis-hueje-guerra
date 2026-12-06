from pathlib import Path

import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    archivos = sorted(DATA_DIR.glob("bank-marketing-campaing-*.csv.gz"))
    datos = pd.concat(
        [pd.read_csv(archivo, compression="gzip") for archivo in archivos],
        ignore_index=True,
    )
    datos = datos.sort_values("client_id").reset_index(drop=True)

    clientes = datos[[
        "client_id", "age", "job", "marital", "education",
        "credit_default", "mortgage"
    ]].copy()
    clientes["job"] = clientes["job"].str.replace(".", "", regex=False).str.replace("-", "_", regex=False)
    clientes["education"] = clientes["education"].str.replace(".", "_", regex=False)
    clientes["education"] = clientes["education"].replace("unknown", pd.NA)
    clientes["credit_default"] = clientes["credit_default"].eq("yes").astype(int)
    clientes["mortgage"] = clientes["mortgage"].eq("yes").astype(int)

    campana = datos[[
        "client_id", "number_contacts", "contact_duration",
        "previous_campaign_contacts", "previous_outcome", "campaign_outcome",
        "month", "day"
    ]].copy()
    campana["previous_outcome"] = campana["previous_outcome"].eq("success").astype(int)
    campana["campaign_outcome"] = campana["campaign_outcome"].eq("yes").astype(int)
    meses = {
        "jan": "01", "feb": "02", "mar": "03", "apr": "04",
        "may": "05", "jun": "06", "jul": "07", "aug": "08",
        "sep": "09", "oct": "10", "nov": "11", "dec": "12",
    }
    campana["last_contact_date"] = (
        "2022-"
        + campana["month"].str.lower().map(meses)
        + "-"
        + campana["day"].astype(str).str.zfill(2)
    )
    campana = campana[[
        "client_id", "number_contacts", "contact_duration",
        "previous_campaign_contacts", "previous_outcome", "campaign_outcome",
        "last_contact_date"
    ]]

    economia = datos[["client_id", "cons_price_idx", "euribor_three_months"]].copy()

    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)
    clientes.to_csv(SUBMISSION_DIR / "client.csv", index=False)
    campana.to_csv(SUBMISSION_DIR / "campaign.csv", index=False)
    economia.to_csv(SUBMISSION_DIR / "economics.csv", index=False)

    return clientes, campana, economia
