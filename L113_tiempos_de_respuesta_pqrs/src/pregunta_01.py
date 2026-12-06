from pathlib import Path

import numpy as np
import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"
DIAS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def cargar_canal(nombre_archivo, canal):
    df = pd.read_csv(DATA_DIR / nombre_archivo)
    df = df.drop_duplicates().copy()
    df["channel"] = canal
    df["in_date"] = pd.to_datetime(df["in_date"], errors="coerce")
    df["out_date"] = pd.to_datetime(df["out_date"], errors="coerce")
    return df


def contar_dias_habiles(fecha_entrada, fecha_salida):
    if pd.isna(fecha_entrada) or pd.isna(fecha_salida):
        return np.nan
    inicio = np.datetime64(fecha_entrada.date()) + np.timedelta64(1, "D")
    fin = np.datetime64(fecha_salida.date()) + np.timedelta64(1, "D")
    return int(np.busday_count(inicio, fin))


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    web = cargar_canal("historical_requests_web.csv.gz", "web")
    letter = cargar_canal("historical_requests_letter.csv.gz", "letter")
    df = pd.concat([letter, web], ignore_index=True)

    respondidas = df["out_date"].notna()
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days
    df["business_days"] = [
        contar_dias_habiles(entrada, salida)
        for entrada, salida in zip(df["in_date"], df["out_date"])
    ]
    df["on_time"] = respondidas & df["business_days"].le(15)
    df["year"] = df["in_date"].dt.year

    resumen_canales = []
    for canal in sorted(df["channel"].unique()):
        grupo = df.loc[df["channel"] == canal]
        resumen_canales.append({
            "channel": canal,
            "requests": int(len(grupo)),
            "answered": int(grupo["out_date"].notna().sum()),
            "pending": int(grupo["out_date"].isna().sum()),
            "median_business_days": float(grupo["business_days"].median()),
            "on_time_rate": float(grupo["on_time"].sum() / len(grupo)),
        })
    channel_summary = pd.DataFrame(resumen_canales)[[
        "channel", "requests", "answered", "pending",
        "median_business_days", "on_time_rate"
    ]]

    resumen_anual = []
    for (anio, canal), grupo in df.groupby(["year", "channel"], sort=True):
        resumen_anual.append({
            "year": int(anio),
            "channel": canal,
            "requests": int(len(grupo)),
            "pending": int(grupo["out_date"].isna().sum()),
            "on_time_rate": float(grupo["on_time"].sum() / len(grupo)),
        })
    yearly_summary = pd.DataFrame(resumen_anual)[[
        "year", "channel", "requests", "pending", "on_time_rate"
    ]]

    resumen_dias = []
    for dia in DIAS:
        grupo = df.loc[df["day_name"] == dia]
        resumen_dias.append({
            "day_name": dia,
            "requests": int(len(grupo)),
            "median_calendar_days": float(grupo["calendar_days"].median()),
            "median_business_days": float(grupo["business_days"].median()),
        })
    entry_day_summary = pd.DataFrame(resumen_dias)[[
        "day_name", "requests", "median_calendar_days", "median_business_days"
    ]]

    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)
    channel_summary.to_csv(SUBMISSION_DIR / "channel_summary.csv", index=False)
    yearly_summary.to_csv(SUBMISSION_DIR / "yearly_summary.csv", index=False)
    entry_day_summary.to_csv(SUBMISSION_DIR / "entry_day_summary.csv", index=False)

    return channel_summary, yearly_summary, entry_day_summary
