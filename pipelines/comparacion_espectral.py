
import pandas as pd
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

SALIDA = (
    BASE_DIR /
    "resultados" /
    "comparacion_espectral.csv"
)

CLASES = {
    0: "Agua",
    1: "Vegetacion natural",
    2: "Agricultura",
    3: "Zona urbana",
    4: "Suelo desnudo"
}

VARIABLES = [
    "B2", "B3", "B4",
    "B8", "B11", "B12",
    "NDVI", "NDMI", "NDWI", "NDBI"
]


# ==========================================
# CARGAR DATASET
# ==========================================

def main():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("COMPARACION ESPECTRAL DE LAS CINCO CLASES")
    print("=" * 55)

    df = pd.read_csv(ARCHIVO)

    # ======================================
    # ESTADISTICAS POR CLASE
    # ======================================

    print("\nESTADISTICAS POR CLASE")

    resumen = (
        df.groupby("clase")[VARIABLES]
        .agg(["mean", "median", "std"])
        .round(4)
    )

    for codigo, nombre in CLASES.items():

        print("\n" + "-" * 45)
        print(f"CLASE {codigo}: {nombre}")

        if codigo not in resumen.index:
            continue

        print(
            resumen.loc[codigo].to_string()
        )

    # ======================================
    # DISTRIBUCION DE NDVI Y NDWI
    # ======================================

    print("\nDISTRIBUCION DE NDVI Y NDWI")

    for codigo, nombre in CLASES.items():

        datos = df[df["clase"] == codigo]

        print(f"\n{nombre}")

        print(
            datos[
                ["NDVI", "NDWI", "NDMI", "NDBI"]
            ].describe().round(4).to_string()
        )

    # ======================================
    # GUARDAR RESULTADOS
    # ======================================

    resumen.to_csv(SALIDA)

    print("\nArchivo generado:")
    print(SALIDA)

    print("\nCOMPARACION FINALIZADA")


if __name__ == "__main__":
    main()
