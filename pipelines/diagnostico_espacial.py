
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

TAMANO_BLOQUE = 0.02

NOMBRES = {
    0: "Agua",
    1: "Vegetacion natural",
    2: "Agricultura",
    3: "Zona urbana",
    4: "Suelo desnudo"
}


# ==========================================
# CARGAR DATASET
# ==========================================

df = pd.read_csv(ARCHIVO)

print("=" * 55)
print("AGROINTEL-NOPALUCAN")
print("DIAGNOSTICO ESPACIAL DE MUESTRAS")
print("=" * 55)


# ==========================================
# CREAR BLOQUES GEOGRAFICOS
# ==========================================

df["bloque_x"] = np.floor(
    (df["longitud"] - df["longitud"].min())
    / TAMANO_BLOQUE
).astype(int)

df["bloque_y"] = np.floor(
    (df["latitud"] - df["latitud"].min())
    / TAMANO_BLOQUE
).astype(int)

df["bloque"] = (
    df["bloque_x"].astype(str)
    + "_"
    + df["bloque_y"].astype(str)
)


# ==========================================
# DISTRIBUCION POR BLOQUES
# ==========================================

print("\nBLOQUES GEOGRAFICOS POR CLASE")

for codigo, nombre in NOMBRES.items():

    datos = df[df["clase"] == codigo]

    bloques = datos["bloque"].nunique()

    print(
        f"{nombre}: "
        f"{len(datos)} muestras "
        f"en {bloques} bloques"
    )


# ==========================================
# DISTRIBUCION DETALLADA
# ==========================================

print("\nDISTRIBUCION DE AGUA POR BLOQUE")

agua = df[df["clase"] == 0]

if len(agua) > 0:

    resumen = (
        agua.groupby("bloque")
        .size()
        .sort_values(ascending=False)
    )

    print(resumen.to_string())

else:

    print("No existen muestras de agua.")


# ==========================================
# DISTRIBUCION GENERAL
# ==========================================

print("\nMUESTRAS POR BLOQUE")

print(
    df.groupby("bloque")
    .size()
    .describe()
)


# ==========================================
# RESULTADO
# ==========================================

print("\nDIAGNOSTICO FINALIZADO")

print("\nUBICACION DE MUESTRAS DE AGUA")

print(
    agua.groupby("bloque")[
        ["longitud", "latitud"]
    ].agg(["min", "max", "mean"]).round(5)
)

print("=" * 55)
