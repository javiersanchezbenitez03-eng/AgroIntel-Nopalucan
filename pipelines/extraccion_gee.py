
import os
import ee

from pathlib import Path
from dotenv import load_dotenv


# ==========================================
# 1. CONFIGURACION DEL PROYECTO
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GEE_PROJECT_ID = os.getenv("GEE_PROJECT_ID")

if not GEE_PROJECT_ID:
    raise ValueError("Falta configurar GEE_PROJECT_ID en .env")


# ==========================================
# 2. CONEXION CON GOOGLE EARTH ENGINE
# ==========================================

def conectar_gee():
    try:
        ee.Initialize(project=GEE_PROJECT_ID)
        print("Conexion con Google Earth Engine exitosa")
        return True

    except Exception as error:
        print(f"Error de conexion: {error}")
        return False


# ==========================================
# 3. DELIMITACION DE NOPALUCAN
# ==========================================


def obtener_limite_municipal():

    print("\nBuscando municipio de Nopalucan...")

    municipios = ee.FeatureCollection(
        "FAO/GAUL/2025/level2"
    )

    municipio = (
        municipios
        .filter(ee.Filter.eq("GAUL0_NAME", "Mexico"))
        .filter(ee.Filter.eq("GAUL1_NAME", "Puebla"))
        .filter(ee.Filter.stringContains(
            "GAUL2_NAME", "Nopalucan"
        ))
    )

    cantidad = municipio.size().getInfo()

    print(f"Coincidencias encontradas: {cantidad}")

    if cantidad == 0:
        print("No se encontro el municipio.")
        return None

    nombres = municipio.aggregate_array(
        "GAUL2_NAME"
    ).getInfo()

    print("Municipios encontrados:", nombres)

    if cantidad != 1:
        print("Se encontraron varias coincidencias.")
        return None

    geometria = ee.Feature(
        municipio.first()
    ).geometry()

    area = geometria.area().divide(1000000).getInfo()

    print(f"Area aproximada: {area:.2f} km2")

    return geometria



# ==========================================
# 4. CONSULTA DE IMAGENES SENTINEL-2
# ==========================================

def consultar_sentinel2(geometria):

    print("\nConsultando Sentinel-2...")

    coleccion = (
        ee.ImageCollection(
            "COPERNICUS/S2_SR_HARMONIZED"
        )
        .filterBounds(geometria)
        .filter(
            ee.Filter.lt(
                "CLOUDY_PIXEL_PERCENTAGE", 40
            )
        )
    )

    print("\nDISPONIBILIDAD DE IMAGENES")

    resultados = {}

    for anio in range(2024, 2027):

        inicio = f"{anio}-01-01"
        fin = f"{anio + 1}-01-01"

        imagenes = (
            coleccion
            .filterDate(inicio, fin)
        )

        cantidad = imagenes.size().getInfo()

        resultados[anio] = cantidad

        print(
            f"{anio}: {cantidad} imagenes "
            f"con nubosidad menor al 40%"
        )

    return resultados


# ==========================================
# 5. EJECUCION PRINCIPAL
# ==========================================

def main():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("EXTRACCION DE DATOS SATELITALES")
    print("=" * 55)

    if not conectar_gee():
        return

    geometria = obtener_limite_municipal()

    if geometria is None:
        print("\nNo se puede continuar sin el limite municipal.")
        return

    resultados = consultar_sentinel2(geometria)

    print("\nRESUMEN DE DISPONIBILIDAD")

    for anio, cantidad in resultados.items():
        print(f"{anio}: {cantidad} imagenes")

    print("\nConsulta finalizada correctamente.")


if __name__ == "__main__":
    main()
