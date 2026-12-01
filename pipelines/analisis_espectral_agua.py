
import pandas as pd
import numpy as np

from pathlib import Path


# ==========================================
# CONFIGURACION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

ARCHIVO = (
    BASE_DIR /
    "resultados" /
    "dataset_agrointel.csv"
)

AUDITORIA = (
    BASE_DIR /
    "resultados" /
    "auditoria_agua.csv"
)

SALIDA = (
    BASE_DIR /
    "resultados" /
    "analisis_espectral_agua.csv"
)

VARIABLES = [
    "B2", "B3", "B4",
    "B8", "B11", "B12",
    "NDVI", "NDMI", "NDWI", "NDBI"
]


# ==========================================
# CARGAR INFORMACION
# ==========================================

def cargar_datos():

    df = pd.read_csv(ARCHIVO)
    auditoria = pd.read_csv(AUDITORIA)

    # Recuperar identificador por el orden original.
    agua = df[
        pd.to_numeric(df["clase"], errors="coerce") == 0
    ].copy().reset_index(drop=True)

    if len(agua) != len(auditoria):
        raise ValueError(
            "La cantidad de muestras no coincide "
            "con el archivo de auditoria."
        )

    agua["worldcover"] = auditoria["worldcover"]
    agua["probabilidad_agua"] = (
        auditoria["probabilidad_agua"]
    )
    agua["frecuencia_agua"] = (
        auditoria["frecuencia_agua"]
    )

    return df, agua


# ==========================================
# COMPARAR CLASES
# ==========================================

def analizar(df, agua):

    print("\n" + "=" * 55)
    print("ANALISIS ESPECTRAL DE MUESTRAS")
    print("=" * 55)

    # Comparar agua contra las otras cuatro clases.
    otros = df[df["clase"] != 0]

    resultados = []

    for variable in VARIABLES:

        media_agua = agua[variable].mean()
        media_otros = otros[variable].mean()

        diferencia = media_agua - media_otros

        resultados.append({
            "variable": variable,
            "media_agua": media_agua,
            "media_otras_clases": media_otros,
            "diferencia": diferencia
        })

    resumen = pd.DataFrame(resultados)

    print("\nCOMPARACION DE MEDIAS")

    print(
        resumen.round(5).to_string(index=False)
    )

    print("\nAGUA SEGUN WORLDCOVER")

    print(
        agua.groupby("worldcover")[VARIABLES]
        .mean()
        .round(5)
        .to_string()
    )

    print("\nAGUA SEGUN DYNAMIC WORLD")

    print(
        agua.groupby(
            pd.cut(
                agua["probabilidad_agua"],
                bins=[-0.01, 0.10, 0.20, 0.30, 1],
                labels=[
                    "Muy baja",
                    "Baja",
                    "Moderada",
                    "Alta"
                ]
            ),
            observed=False
        )[VARIABLES]
        .mean()
        .round(5)
        .to_string()
    )

    resumen.to_csv(
        SALIDA,
        index=False,
        encoding="utf-8"
    )

    print("\nArchivo generado:")
    print(SALIDA)

    print("\nANALISIS FINALIZADO")


# ==========================================
# EJECUCION
# ==========================================

def main():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("ANALISIS ESPECTRAL DEL AGUA")
    print("=" * 55)

    df, agua = cargar_datos()

    analizar(df, agua)


if __name__ == "__main__":
    main()
