
import ee
import pandas as pd
from pathlib import Path

from pipelines.extraccion_gee import conectar_gee


# ==================================================
# 1. CONFIGURACION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

ARCHIVO_DATASET = (
    BASE_DIR / "resultados" / "dataset_agrointel.csv"
)

ARCHIVO_SALIDA = (
    BASE_DIR / "resultados" / "auditoria_agua.csv"
)

ANIO = 2021
UMBRAL_AGUA = 0.50


# ==================================================
# 2. CARGAR MUESTRAS DE AGUA
# ==================================================

def cargar_muestras():

    print("\nCargando dataset...")

    df = pd.read_csv(ARCHIVO_DATASET)

    agua = df[
        pd.to_numeric(df["clase"], errors="coerce") == 0
    ].copy()

    agua = agua.reset_index(drop=True)

    print(f"Total de registros: {len(df)}")
    print(f"Muestras de agua: {len(agua)}")

    if agua.empty:
        raise RuntimeError("No existen muestras de agua.")

    return agua


# ==================================================
# 3. CONSULTAR REFERENCIAS SATELITALES
# ==================================================

def auditar_muestras(agua):

    print("\nConsultando referencias satelitales...")

    puntos = []

    for i, fila in agua.iterrows():

        punto = ee.Feature(
            ee.Geometry.Point([
                float(fila["longitud"]),
                float(fila["latitud"])
            ]),
            {
                "id": int(i),
                "longitud": float(fila["longitud"]),
                "latitud": float(fila["latitud"])
            }
        )

        puntos.append(punto)

    coleccion_puntos = ee.FeatureCollection(puntos)

    # ----------------------------------------------
    # ESA WORLDCOVER 2021
    # ----------------------------------------------

    print("Preparando ESA WorldCover...")

    worldcover = (
        ee.ImageCollection("ESA/WorldCover/v200")
        .first()
        .select("Map")
    )

    # ----------------------------------------------
    # DYNAMIC WORLD 2021
    # ----------------------------------------------

    print("Preparando Dynamic World...")

    dynamic_world = (
        ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
        .filterDate(
            "2021-01-01",
            "2022-01-01"
        )
        .filterBounds(coleccion_puntos.geometry())
        .select("water")
    )

    cantidad = dynamic_world.size().getInfo()

    print(f"Imagenes Dynamic World: {cantidad}")

    if cantidad == 0:
        raise RuntimeError(
            "No existen imagenes Dynamic World."
        )

    # Probabilidad media de agua.
    probabilidad = (
        dynamic_world
        .mean()
        .rename("probabilidad_agua")
    )

    # Frecuencia de observaciones con probabilidad > 0.5.
    frecuencia = (
        dynamic_world
        .map(
            lambda imagen: (
                imagen.gt(UMBRAL_AGUA)
                .rename("frecuencia_agua")
            )
        )
        .mean()
    )

    # ----------------------------------------------
    # COMBINAR REFERENCIAS
    # ----------------------------------------------

    referencias = (
        probabilidad
        .addBands(frecuencia)
        .addBands(
            worldcover.rename("worldcover")
        )
        .unmask(-1)
    )

    print("\nAnalizando ubicaciones...")

    resultado = referencias.sampleRegions(
        collection=coleccion_puntos,
        properties=[
            "id",
            "longitud",
            "latitud"
        ],
        scale=10,
        geometries=False,
        tileScale=4
    )

    datos = resultado.getInfo()["features"]

    if not datos:
        raise RuntimeError(
            "No se obtuvieron resultados de auditoria."
        )

    registros = [
        elemento["properties"]
        for elemento in datos
    ]

    auditoria = pd.DataFrame(registros)

    return auditoria


# ==================================================
# 4. ANALIZAR RESULTADOS
# ==================================================

def analizar_resultados(auditoria):

    print("\n" + "=" * 55)
    print("RESULTADOS DE AUDITORIA DE AGUA")
    print("=" * 55)

    valido = auditoria[
        auditoria["probabilidad_agua"] >= 0
    ]

    print(
        "\nProbabilidad media de agua: "
        f"{valido['probabilidad_agua'].mean():.4f}"
    )

    print("\nDISTRIBUCION DE PROBABILIDAD")

    print(
        f"Alta (>= 0.70): "
        f"{(valido['probabilidad_agua'] >= 0.70).sum()}"
    )

    print(
        f"Media (0.50 - 0.69): "
        f"{((valido['probabilidad_agua'] >= 0.50) & (valido['probabilidad_agua'] < 0.70)).sum()}"
    )

    print(
        f"Baja (< 0.50): "
        f"{(valido['probabilidad_agua'] < 0.50).sum()}"
    )

    print("\nFRECUENCIA DE AGUA")

    print(
        valido["frecuencia_agua"].describe()
    )

    print("\nCLASES ESA WORLDCOVER")

    print(
        auditoria["worldcover"].value_counts()
        .sort_index()
    )

    print("\nAUDITORIA FINALIZADA")


# ==================================================
# 5. GUARDAR RESULTADOS
# ==================================================

def guardar_resultados(auditoria):

    auditoria.to_csv(
        ARCHIVO_SALIDA,
        index=False,
        encoding="utf-8"
    )

    print("\nArchivo generado:")
    print(ARCHIVO_SALIDA)


# ==================================================
# 6. EJECUCION PRINCIPAL
# ==================================================

def main():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("AUDITORIA DE MUESTRAS DE AGUA")
    print("=" * 55)

    conectar_gee()

    agua = cargar_muestras()

    auditoria = auditar_muestras(agua)

    analizar_resultados(auditoria)

    guardar_resultados(auditoria)

    print("\nPROCESO COMPLETADO CORRECTAMENTE")


if __name__ == "__main__":

    main()
