from pathlib import Path

import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"


def construir_dataset(div):
    registros = []

    for sentimiento in ["negative", "neutral", "positive"]:
        carpeta = DATA_DIR / div / sentimiento
        for archivo in sorted(carpeta.glob("*.txt"), key=lambda ruta: ruta.name):
            frase = archivo.read_text(encoding="utf-8").strip()
            registros.append({"phrase": frase, "target": sentimiento})

    return pd.DataFrame(registros, columns=["phrase", "target"])


def pregunta_01():
    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)

    train = construir_dataset("train")
    test = construir_dataset("test")

    train.to_csv(SUBMISSION_DIR / "train_dataset.csv", index=False)
    test.to_csv(SUBMISSION_DIR / "test_dataset.csv", index=False)

    return train, test
