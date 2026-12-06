from pathlib import Path

import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "superstore_orders.csv.gz"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"


def resumir_grupo(df, columnas=None):
    agrupado = df.groupby(columnas, dropna=False) if columnas else [(None, df)]
    resultados = []

    for clave, grupo in agrupado:
        ventas = grupo["Sales"].sum()
        utilidad = grupo["Profit"].sum()
        perdidas = grupo.loc[grupo["Profit"] < 0, "Profit"]
        registro = {
            "lines": int(len(grupo)),
            "sales": float(ventas),
            "profit": float(utilidad),
            "profit_margin": float(utilidad / ventas) if ventas else 0.0,
            "loss_line_rate": float((grupo["Profit"] < 0).mean()),
            "lost_profit": float(-perdidas.sum()),
        }
        resultados.append((clave, registro))

    return resultados


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(INPUT_FILE, sep=";", decimal=",", encoding="utf-8-sig")
    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
    df["Profit"] = pd.to_numeric(df["Profit"], errors="coerce")
    df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce")

    resumen = resumir_grupo(df)[0][1]
    resumen = {
        "lines": resumen["lines"],
        "orders": int(df["Order ID"].nunique()),
        "sales": resumen["sales"],
        "profit": resumen["profit"],
        "profit_margin": resumen["profit_margin"],
        "loss_lines": int((df["Profit"] < 0).sum()),
        "loss_line_rate": resumen["loss_line_rate"],
        "lost_profit": resumen["lost_profit"],
    }
    profitability = pd.DataFrame([resumen])

    df["discount_band"] = pd.cut(
        df["Discount"],
        bins=[-0.0000001, 0, 0.05, 0.10, float("inf")],
        labels=["0%", "1%-5%", "6%-10%", "más de 10%"],
        right=True,
    )
    orden = ["0%", "1%-5%", "6%-10%", "más de 10%"]
    filas_descuento = []
    for banda in orden:
        grupo = df.loc[df["discount_band"] == banda]
        resumen_grupo = resumir_grupo(grupo)[0][1]
        filas_descuento.append({"discount_band": banda, **resumen_grupo})
    discount_summary = pd.DataFrame(filas_descuento)[[
        "discount_band", "lines", "sales", "profit", "profit_margin",
        "loss_line_rate", "lost_profit"
    ]]

    segmentos = []
    agrupado = df.groupby(["Customer Segment", "Product Category"], dropna=False)
    for (segmento, categoria), grupo in agrupado:
        if len(grupo) < 100:
            continue
        resumen_grupo = resumir_grupo(grupo)[0][1]
        segmentos.append({
            "Customer Segment": segmento,
            "Product Category": categoria,
            **resumen_grupo,
        })
    priority_segments = pd.DataFrame(segmentos).sort_values(
        "lost_profit", ascending=False
    ).head(5)
    priority_segments = priority_segments[[
        "Customer Segment", "Product Category", "lines", "sales", "profit",
        "profit_margin", "lost_profit"
    ]].reset_index(drop=True)

    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)
    profitability.to_csv(SUBMISSION_DIR / "profitability_summary.csv", index=False)
    discount_summary.to_csv(SUBMISSION_DIR / "discount_summary.csv", index=False)
    priority_segments.to_csv(SUBMISSION_DIR / "priority_segments.csv", index=False)

    return profitability, discount_summary, priority_segments
