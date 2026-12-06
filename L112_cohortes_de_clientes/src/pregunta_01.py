from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "sales.csv.gz"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"


def build_cohort_analysis() -> pd.DataFrame:
    df = pd.read_csv(INPUT_FILE, parse_dates=["OrderDate"])
    df = df.dropna(subset=["CustomerID", "OrderDate"]).copy()
    df["order_month"] = df["OrderDate"].dt.to_period("M")

    primeras_compras = df.groupby("CustomerID")["order_month"].min()
    df["cohort_period"] = df["CustomerID"].map(primeras_compras)
    df["cohort_month"] = df["cohort_period"].astype(str)
    df["period_index"] = (
        (df["order_month"].dt.year - df["cohort_period"].dt.year) * 12
        + df["order_month"].dt.month
        - df["cohort_period"].dt.month
    )

    activos = df.groupby(["cohort_month", "period_index"])["CustomerID"].nunique()
    tabla = activos.rename("active_customers").reset_index()
    tamanos = tabla.loc[tabla["period_index"] == 0, ["cohort_month", "active_customers"]]
    tamanos = tamanos.rename(columns={"active_customers": "cohort_size"})
    tabla = tabla.merge(tamanos, on="cohort_month", how="left")
    tabla["retention_rate"] = tabla["active_customers"] / tabla["cohort_size"]
    tabla = tabla[[
        "cohort_month", "period_index", "active_customers", "cohort_size",
        "retention_rate"
    ]].sort_values(["cohort_month", "period_index"]).reset_index(drop=True)

    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(SUBMISSION_DIR / "cohort_retention.csv", index=False)

    matriz = tabla.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )
    valores = np.ma.masked_invalid(matriz.to_numpy(dtype=float))
    alto = max(5, len(matriz) * 0.35)
    ancho = max(8, len(matriz.columns) * 0.65)
    figura, eje = plt.subplots(figsize=(ancho, alto))
    imagen = eje.imshow(valores, aspect="auto", cmap="YlGnBu", vmin=0, vmax=1)
    eje.set_yticks(range(len(matriz.index)))
    eje.set_yticklabels(matriz.index)
    eje.set_xticks(range(len(matriz.columns)))
    eje.set_xticklabels(matriz.columns)
    eje.set_xlabel("Meses desde la primera compra")
    eje.set_ylabel("Cohorte de primera compra")
    eje.set_title("Retención mensual por cohorte")
    barra = figura.colorbar(imagen, ax=eje)
    barra.set_label("Retención")
    barra.ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda valor, posicion: f"{valor:.0%}"))

    for fila in range(valores.shape[0]):
        for columna in range(valores.shape[1]):
            valor = matriz.iloc[fila, columna]
            if pd.notna(valor):
                eje.text(columna, fila, f"{valor:.0%}", ha="center", va="center", fontsize=7)

    figura.tight_layout()
    figura.savefig(SUBMISSION_DIR / "cohort_retention_heatmap.png", dpi=160)
    plt.close(figura)
    return tabla
