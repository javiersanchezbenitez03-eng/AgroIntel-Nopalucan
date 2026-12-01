
import pandas as pd
from pathlib import Path


# ==========================================
# CONFIGURACION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

ARCHIVO = (
    BASE_DIR /
    "resultados" /
    "auditoria_agua.csv"
)

SALIDA = (
    BASE_DIR /
    "resultados" /
    "muestras_agua_dudosas.csv"
)


# ==========================================
# CARGAR AUDITORIA
# ==========================================

def main():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("REVISION DE MUESTRAS DE AGUA")
    print("=" * 55)

    df = pd.read_csv(ARCHIVO)

    # Separar muestras según ESA WorldCover.
    agua_confirmada = df[
        df["worldcover"] == 80
    ].copy()

    discrepantes = df[
        df["worldcover"] != 80
    ].copy()

    print("\nDISTRIBUCION")

    print(
        f"WorldCover agua: {len(agua_confirmada)}"
    )

    print(
        f"Otras clases: {len(discrepantes)}"
    )

    print("\nCLASES DISCREPANTES")

    print(
        discrepantes["worldcover"]
        .value_counts()
        .sort_index()
    )

    print("\nPROBABILIDAD DYNAMIC WORLD")

    print(
        df["probabilidad_agua"].describe()
    )

    print("\nMUESTRAS CON MAYOR PROBABILIDAD")

    print(
        df.nlargest(
            10,
            "probabilidad_agua"
        )[
            [
                "longitud",
                "latitud",
                "worldcover",
                "probabilidad_agua",
                "frecuencia_agua"
            ]
        ].to_string(index=False)
    )

    # Guardar muestras discrepantes.
    discrepantes.to_csv(
        SALIDA,
        index=False,
        encoding="utf-8"
    )

    print("\nArchivo de discrepancias generado:")
    print(SALIDA)

    print("\nREVISION FINALIZADA")


if __name__ == "__main__":
    main()
