import re
from pathlib import Path

import pandas as pd


DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "clusters_report.txt"


def pregunta_01():
    lineas = DATA_FILE.read_text(encoding="utf-8").splitlines()
    registros = []
    actual = None

    for linea in lineas:
        coincidencia = re.match(
            r"^\s*(\d+)\s+(\d+)\s+([0-9]+,[0-9]+)\s*%\s*(.*)$",
            linea,
        )

        if coincidencia:
            if actual is not None:
                registros.append(actual)

            cluster, cantidad, porcentaje, palabras = coincidencia.groups()
            actual = {
                "cluster": int(cluster),
                "cantidad_de_palabras_clave": int(cantidad),
                "porcentaje_de_palabras_clave": float(porcentaje.replace(",", ".")),
                "principales_palabras_clave": palabras,
            }
        elif actual is not None and linea.strip():
            actual["principales_palabras_clave"] += " " + linea.strip()

    if actual is not None:
        registros.append(actual)

    for registro in registros:
        registro["principales_palabras_clave"] = re.sub(
            r"\s+", " ", registro["principales_palabras_clave"]
        ).strip().rstrip("., ")

    return pd.DataFrame(registros)
