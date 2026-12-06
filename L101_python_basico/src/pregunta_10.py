import csv
import gzip
from collections import defaultdict
from pathlib import Path


DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"


def leer_datos():
    with gzip.open(DATA_FILE, "rt", encoding="utf-8", newline="") as archivo:
        return list(csv.reader(archivo, delimiter="\t"))


def separar_metricas(texto):
    metricas = []
    for elemento in texto.split(","):
        clave, valor = elemento.split(":")
        metricas.append((clave, int(valor)))
    return metricas



def pregunta_10():
    resultado = []
    for fila in leer_datos():
        cantidad_codigos = len(fila[3].split(","))
        cantidad_metricas = len(fila[4].split(","))
        resultado.append((fila[0], cantidad_codigos, cantidad_metricas))
    return resultado
