
import ee
import csv
from pathlib import Path
from datetime import datetime

from pipelines.extraccion_gee import (
    conectar_gee,
    obtener_limite_municipal
)


# ==========================================
# 1. CONFIGURACION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
CARPETA_RESULTADOS = BASE_DIR / "resultados"

CARPETA_RESULTADOS.mkdir(
    parents=True,
    exist_ok=True
)

ESCALA = 20

BANDAS = [
    "B2", "B3", "B4", "B8", "B11", "B12"
]


# ==========================================
# 2. MASCARA DE NUBES Y SOMBRAS
# ==========================================

def eliminar_nubes(imagen):

    scl = imagen.select("SCL")

    mascara = (
        scl.neq(0)
        .And(scl.neq(1))
        .And(scl.neq(3))
        .And(scl.neq(8))
        .And(scl.neq(9))
        .And(scl.neq(10))
        .And(scl.neq(11))
    )

    return imagen.updateMask(mascara)


# ==========================================
# 3. CALCULAR INDICES ESPECTRALES
# ==========================================

def calcular_indices(imagen):

    ndvi = imagen.normalizedDifference(
        ["B8", "B4"]
    ).rename("NDVI")

    ndmi = imagen.normalizedDifference(
        ["B8", "B11"]
    ).rename("NDMI")

    ndwi = imagen.normalizedDifference(
        ["B3", "B8"]
    ).rename("NDWI")

    ndbi = imagen.normalizedDifference(
        ["B11", "B8"]
    ).rename("NDBI")

    return imagen.addBands([
        ndvi,
        ndmi,
        ndwi,
        ndbi
    ])


# ==========================================
# 4. CREAR COMPOSICION ANUAL
# ==========================================

def crear_composicion(geometria, anio):

    inicio = f"{anio}-01-01"
    fin = f"{anio + 1}-01-01"

    coleccion = (
        ee.ImageCollection(
            "COPERNICUS/S2_SR_HARMONIZED"
        )
        .filterBounds(geometria)
        .filterDate(inicio, fin)
        .filter(
            ee.Filter.lt(
                "CLOUDY_PIXEL_PERCENTAGE", 40
            )
        )
        .map(eliminar_nubes)
    )

    cantidad = coleccion.size().getInfo()

    print(f"\nAño: {anio}")
    print(f"Imagenes disponibles: {cantidad}")

    if cantidad == 0:
        print("No hay imagenes para este periodo.")
        return None, None

    composicion = coleccion.median()

    composicion = composicion.select(BANDAS)

    composicion = calcular_indices(composicion)

    return composicion.clip(geometria), cantidad


# ==========================================
# 5. CALCULAR ESTADISTICAS
# ==========================================

def obtener_estadisticas(imagen, geometria):

    bandas_indices = [
        "NDVI",
        "NDMI",
        "NDWI",
        "NDBI"
    ]

    estadisticas = (
        imagen.select(bandas_indices)
        .reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=geometria,
            scale=ESCALA,
            maxPixels=1e9,
            tileScale=4
        )
    )

    return estadisticas.getInfo()


# ==========================================
# 6. GUARDAR RESULTADOS CSV
# ==========================================

def guardar_resultados(resultados):

    ruta = (
        CARPETA_RESULTADOS /
        "estadisticas_indices.csv"
    )

    campos = [
        "anio",
        "imagenes",
        "NDVI",
        "NDMI",
        "NDWI",
        "NDBI"
    ]

    with open(
        ruta,
        "w",
        newline="",
        encoding="utf-8"
    ) as archivo:

        escritor = csv.DictWriter(
            archivo,
            fieldnames=campos
        )

        escritor.writeheader()
        escritor.writerows(resultados)

    print(f"\nArchivo CSV generado: {ruta}")


# ==========================================
# 7. EJECUCION PRINCIPAL
# ==========================================

def main():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("CALCULO DE INDICES ESPECTRALES")
    print("=" * 55)

    if not conectar_gee():
        return

    geometria = obtener_limite_municipal()

    if geometria is None:
        print("No se pudo obtener el municipio.")
        return

    resultados = []

    for anio in [2024, 2025, 2026]:

        imagen, cantidad = crear_composicion(
            geometria,
            anio
        )

        if imagen is None:
            continue

        print("Calculando indices espectrales...")

        estadisticas = obtener_estadisticas(
            imagen,
            geometria
        )

        fila = {
            "anio": anio,
            "imagenes": cantidad,
            "NDVI": estadisticas.get("NDVI"),
            "NDMI": estadisticas.get("NDMI"),
            "NDWI": estadisticas.get("NDWI"),
            "NDBI": estadisticas.get("NDBI")
        }

        resultados.append(fila)

        print("\nResultados:")

        for indice in [
            "NDVI", "NDMI", "NDWI", "NDBI"
        ]:
            valor = fila[indice]

            if valor is not None:
                print(f"{indice}: {valor:.4f}")
            else:
                print(f"{indice}: Sin datos")

    if resultados:
        guardar_resultados(resultados)

    print("\nProcesamiento finalizado.")


if __name__ == "__main__":
    main()
