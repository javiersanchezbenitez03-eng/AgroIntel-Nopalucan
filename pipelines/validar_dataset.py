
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

print("=" * 55)
print("AGROINTEL-NOPALUCAN")
print("VALIDACION DEL DATASET")
print("=" * 55)

# ==========================================
# CARGAR DATASET
# ==========================================

df = pd.read_csv(ARCHIVO)

print("\n1. DIMENSIONES DEL DATASET")

print(f"Registros: {df.shape[0]}")
print(f"Columnas: {df.shape[1]}")

print("\n2. COLUMNAS DISPONIBLES")

print(df.columns.tolist())

# ==========================================
# VALORES NULOS
# ==========================================

print("\n3. VALORES NULOS")

print(df.isnull().sum())

# ==========================================
# REGISTROS DUPLICADOS
# ==========================================

print("\n4. REGISTROS DUPLICADOS")

print(df.duplicated().sum())

# ==========================================
# DISTRIBUCION DE CLASES
# ==========================================

print("\n5. DISTRIBUCION DE CLASES")

nombres = {
    0: "Agua",
    1: "Vegetacion natural",
    2: "Agricultura",
    3: "Zona urbana",
    4: "Suelo desnudo"
}

conteo = df["clase"].value_counts().sort_index()

for codigo, cantidad in conteo.items():

    nombre = nombres.get(
        int(codigo),
        "Desconocido"
    )

    porcentaje = cantidad / len(df) * 100

    print(
        f"{codigo} - {nombre}: "
        f"{cantidad} ({porcentaje:.2f}%)"
    )

# ==========================================
# ESTADISTICAS
# ==========================================

print("\n6. ESTADISTICAS DESCRIPTIVAS")

print(
    df[
        [
            "B2", "B3", "B4",
            "B8", "B11", "B12",
            "NDVI", "NDMI", "NDWI", "NDBI"
        ]
    ].describe().round(4)
)

# ==========================================
# VALIDACION GEOGRAFICA
# ==========================================

print("\n7. VALIDACION DE COORDENADAS")

print("Longitud minima:", df["longitud"].min())
print("Longitud maxima:", df["longitud"].max())

print("Latitud minima:", df["latitud"].min())
print("Latitud maxima:", df["latitud"].max())

# ==========================================
# CORRELACION NDMI / NDBI
# ==========================================

print("\n8. CORRELACION NDMI Y NDBI")

print(
    df["NDMI"].corr(df["NDBI"])
)

# ==========================================
# RESULTADO
# ==========================================

print("\n" + "=" * 55)
print("VALIDACION FINALIZADA")
print("=" * 55)
