import csv
import time
from pathlib import Path

import ee
import joblib
import numpy as np
import pandas as pd
import rasterio
import requests

from rasterio.io import MemoryFile

from pipelines.extraccion_gee import (
    conectar_gee,
    obtener_limite_municipal
)

from pipelines.indices_espectrales import (
    crear_composicion
)


# ==================================================
# 1. CONFIGURACION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CARPETA_RESULTADOS = BASE_DIR / "resultados"

CARPETA_MAPAS = CARPETA_RESULTADOS / "mapas"

CARPETA_MAPAS.mkdir(
    parents=True,
    exist_ok=True
)

ARCHIVO_MODELO = (
    BASE_DIR /
    "modelos" /
    "random_forest_agrointel.pkl"
)

ANIOS = [2024, 2025, 2026]

ESCALA = 20

CRS = "EPSG:32614"

SIN_DATOS = -9999

MAX_INTENTOS = 5

VARIABLES = [
    "B2", "B3", "B4",
    "B8", "B11", "B12",
    "NDVI", "NDMI", "NDWI"
]

CLASES = {
    0: "Agua",
    1: "Vegetacion natural",
    2: "Agricultura",
    3: "Zona urbana",
    4: "Suelo desnudo"
}

COLORES = {
    0: (37, 99, 235, 255),
    1: (22, 101, 52, 255),
    2: (132, 204, 22, 255),
    3: (220, 38, 38, 255),
    4: (212, 165, 116, 255),
    255: (0, 0, 0, 0)
}


# ==================================================
# 2. PREPARAR IMAGEN PARA RANDOM FOREST
# ==================================================

def preparar_imagen(imagen):

    bandas = [
        "B2", "B3", "B4",
        "B8", "B11", "B12"
    ]

    # Convertir bandas a reflectancia.
    # Sentinel-2 utiliza un factor de escala de 0.0001.

    reflectancia = (
        imagen.select(bandas)
        .multiply(0.0001)
        .toFloat()
    )

    indices = imagen.select([
        "NDVI",
        "NDMI",
        "NDWI"
    ]).toFloat()

    imagen_final = (
        reflectancia
        .addBands(indices)
        .select(VARIABLES)
    )

    return imagen_final


# ==================================================
# 3. DESCARGAR BANDAS DESDE EARTH ENGINE
# ==================================================

def descargar_bandas(imagen, geometria):

    # Descargar en tres grupos para reducir
    # el tamano de cada solicitud.

    grupos = [
        ["B2", "B3", "B4"],
        ["B8", "B11", "B12"],
        ["NDVI", "NDMI", "NDWI"]
    ]

    arreglos = []

    perfil = None

    region = geometria.bounds()

    for numero, grupo in enumerate(grupos, start=1):

        print(
            f"Descargando grupo {numero}/3: "
            f"{', '.join(grupo)}"
        )

        imagen_grupo = (
            imagen.select(grupo)
            .unmask(SIN_DATOS, False)
            .toFloat()
        )

        # ==========================================
        # REINTENTOS AUTOMATICOS DE DESCARGA
        # ==========================================

        for intento in range(1, MAX_INTENTOS + 1):

            try:

                print(
                    f"Intento de descarga "
                    f"{intento}/{MAX_INTENTOS}"
                )

                # Generar una nueva URL en cada intento.

                url = imagen_grupo.getDownloadURL({
                    "region": region,
                    "scale": ESCALA,
                    "crs": CRS,
                    "format": "GEO_TIFF"
                })

                respuesta = requests.get(
                    url,
                    timeout=300
                )

                respuesta.raise_for_status()

                break

            except (
                requests.exceptions.RequestException,
                ee.EEException
            ) as error:

                # No reintentar errores HTTP permanentes.

                if isinstance(
                    error,
                    requests.exceptions.HTTPError
                ):

                    if error.response is not None:

                        codigo = error.response.status_code

                        if codigo not in (
                            408, 429, 500,
                            502, 503, 504
                        ):

                            raise

                print(
                    f"Error durante la descarga: {error}"
                )

                if intento == MAX_INTENTOS:

                    print(
                        "Se agotaron los intentos "
                        "de descarga."
                    )

                    raise

                espera = 15 * intento

                print(
                    f"Esperando {espera} segundos "
                    f"antes de reintentar..."
                )

                time.sleep(espera)

        # ==========================================
        # LEER ARCHIVO DESCARGADO
        # ==========================================

        with MemoryFile(respuesta.content) as memoria:

            with memoria.open() as raster:

                datos = raster.read()

                if raster.count != len(grupo):

                    raise ValueError(
                        "Numero inesperado de bandas."
                    )

                if perfil is None:

                    perfil = raster.profile.copy()

                else:

                    if (
                        raster.width != perfil["width"]
                        or raster.height != perfil["height"]
                        or raster.transform != perfil["transform"]
                        or raster.crs != perfil["crs"]
                    ):

                        raise ValueError(
                            "Las bandas descargadas "
                            "no tienen la misma cuadricula."
                        )

                arreglos.append(datos)

        print("Grupo descargado correctamente.")

    imagen_completa = np.concatenate(
        arreglos,
        axis=0
    )

    return imagen_completa, perfil


# ==================================================
# 4. CLASIFICAR PIXELES
# ==================================================

def clasificar_pixeles(datos, modelo):

    numero_bandas, alto, ancho = datos.shape

    if numero_bandas != len(VARIABLES):

        raise ValueError(
            "El numero de bandas no coincide "
            "con las variables del modelo."
        )

    pixeles = datos.reshape(
        numero_bandas,
        -1
    ).T

    mascara_valida = (
        np.all(np.isfinite(pixeles), axis=1)
        & np.all(pixeles != SIN_DATOS, axis=1)
    )

    indices_validos = np.flatnonzero(
        mascara_valida
    )

    total_validos = len(indices_validos)

    print(f"Pixeles totales: {len(pixeles):,}")
    print(f"Pixeles validos: {total_validos:,}")

    if total_validos == 0:

        raise ValueError(
            "No existen pixeles validos."
        )

    clasificacion = np.full(
        len(pixeles),
        255,
        dtype=np.uint8
    )

    # Procesar por bloques para reducir
    # el consumo de memoria RAM.

    TAMANO_LOTE = 50000

    for inicio in range(
        0,
        total_validos,
        TAMANO_LOTE
    ):

        fin = min(
            inicio + TAMANO_LOTE,
            total_validos
        )

        posiciones = indices_validos[inicio:fin]

        entrada = pd.DataFrame(
            pixeles[posiciones],
            columns=VARIABLES
        )

        predicciones = modelo.predict(entrada)

        clasificacion[posiciones] = (
            predicciones.astype(np.uint8)
        )

        progreso = (
            fin / total_validos
        ) * 100

        print(
            f"Clasificacion: {progreso:.1f}%"
        )

    return clasificacion.reshape(
        alto,
        ancho
    )


# ==================================================
# 5. GUARDAR MAPA GEOTIFF
# ==================================================

def guardar_mapa(
    clasificacion,
    perfil,
    anio
):

    ruta = (
        CARPETA_MAPAS /
        f"clasificacion_{anio}.tif"
    )

    perfil.update(
        driver="GTiff",
        count=1,
        dtype="uint8",
        nodata=255,
        compress="lzw"
    )

    # Guardar primero en un archivo temporal.
    # Evita reutilizar mapas incompletos.

    temporal = ruta.with_suffix(".tmp.tif")

    with rasterio.open(
        temporal,
        "w",
        **perfil
    ) as archivo:

        archivo.write(
            clasificacion,
            1
        )

        archivo.write_colormap(
            1,
            COLORES
        )

        archivo.update_tags(
            proyecto="AgroIntel-Nopalucan",
            modelo="Random Forest V1",
            anio=str(anio),
            resolucion="20 metros"
        )

    # Reemplazar solamente cuando termine
    # correctamente la escritura.

    temporal.replace(ruta)

    print(f"\nMapa generado: {ruta}")

    return ruta


# ==================================================
# 6. RECUPERAR MAPAS EXISTENTES
# ==================================================

def recuperar_mapa(anio):

    ruta = (
        CARPETA_MAPAS /
        f"clasificacion_{anio}.tif"
    )

    if not ruta.exists():

        return None, None

    try:

        with rasterio.open(ruta) as archivo:

            clasificacion = archivo.read(1)

            perfil = archivo.profile.copy()

            etiquetas = archivo.tags()

            # Verificar que el mapa sea compatible.

            if (
                archivo.count != 1
                or archivo.nodata != 255
                or archivo.crs != rasterio.crs.CRS.from_string(CRS)
                or not np.allclose(
                    archivo.res,
                    (ESCALA, ESCALA)
                )
                or etiquetas.get("modelo") != "Random Forest V1"
                or etiquetas.get("anio") != str(anio)
                or not np.isin(
                    clasificacion,
                    [0, 1, 2, 3, 4, 255]
                ).all()
                or not np.any(clasificacion != 255)
            ):

                raise ValueError(
                    "Mapa existente incompatible o vacio."
                )

        print(f"\nEl mapa de {anio} ya existe.")

        print(
            "Mapa validado correctamente. "
            "Reutilizando archivo..."
        )

        return clasificacion, perfil

    except (
        rasterio.errors.RasterioError,
        ValueError
    ) as error:

        print(
            f"No se pudo reutilizar "
            f"el mapa de {anio}: {error}"
        )

        print("Se generara nuevamente.")

        return None, None


# ==================================================
# 7. CALCULAR SUPERFICIES
# ==================================================

def calcular_superficies(
    clasificacion,
    perfil,
    anio
):

    resultados = []

    total_validos = int(
        np.count_nonzero(
            clasificacion != 255
        )
    )

    if total_validos == 0:

        raise ValueError(
            "El mapa no contiene pixeles validos."
        )

    transformacion = perfil["transform"]

    area_pixel_m2 = abs(
        transformacion.a * transformacion.e
        - transformacion.b * transformacion.d
    )

    print("\nSUPERFICIES CLASIFICADAS")
    print("-" * 55)

    for codigo, nombre in CLASES.items():

        cantidad = int(
            np.count_nonzero(
                clasificacion == codigo
            )
        )

        area_m2 = cantidad * area_pixel_m2

        hectareas = area_m2 / 10000

        kilometros2 = area_m2 / 1000000

        porcentaje = (
            cantidad / total_validos * 100
        )

        resultados.append({
            "anio": anio,
            "codigo_clase": codigo,
            "clase": nombre,
            "pixeles": cantidad,
            "hectareas": round(hectareas, 4),
            "km2": round(kilometros2, 4),
            "porcentaje": round(porcentaje, 4)
        })

        print(
            f"{nombre}: "
            f"{hectareas:,.2f} ha "
            f"({porcentaje:.2f}%)"
        )

    area_total = (
        total_validos * area_pixel_m2
    ) / 1000000

    print(
        f"\nSuperficie valida clasificada: "
        f"{area_total:.2f} km2"
    )

    return resultados


# ==================================================
# 8. GUARDAR ESTADISTICAS DE SUPERFICIE
# ==================================================

def guardar_superficies(resultados):

    ruta = (
        CARPETA_RESULTADOS /
        "superficies_clasificacion.csv"
    )

    campos = [
        "anio",
        "codigo_clase",
        "clase",
        "pixeles",
        "hectareas",
        "km2",
        "porcentaje"
    ]

    temporal = ruta.with_suffix(".tmp")

    with open(
        temporal,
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

    temporal.replace(ruta)

    print(
        f"\nEstadisticas guardadas: {ruta}"
    )

    print(
        f"Registros acumulados: {len(resultados)}"
    )


# ==================================================
# 9. PROCESO PRINCIPAL
# ==================================================

def main():

    print("=" * 60)
    print("AGROINTEL-NOPALUCAN")
    print("CLASIFICACION SATELITAL DE USO DE SUELO")
    print("=" * 60)

    if not ARCHIVO_MODELO.exists():

        raise FileNotFoundError(
            f"No existe el modelo: {ARCHIVO_MODELO}"
        )

    modelo = joblib.load(ARCHIVO_MODELO)

    print("\nRandom Forest V1 cargado correctamente.")

    if not conectar_gee():

        raise RuntimeError(
            "No se pudo conectar con Earth Engine."
        )

    geometria = obtener_limite_municipal()

    if geometria is None:

        raise RuntimeError(
            "No se encontro el municipio."
        )

    resultados = []

    for anio in ANIOS:

        print("\n" + "=" * 60)
        print(f"PROCESANDO ANIO {anio}")
        print("=" * 60)

        # ==========================================
        # RECUPERAR MAPA SI YA EXISTE
        # ==========================================

        clasificacion, perfil = recuperar_mapa(anio)

        if clasificacion is not None:

            superficies = calcular_superficies(
                clasificacion,
                perfil,
                anio
            )

            resultados.extend(superficies)

            guardar_superficies(resultados)

            del clasificacion

            print(
                f"\nAnio {anio} recuperado correctamente."
            )

            continue

        # ==========================================
        # GENERAR MAPA NUEVO
        # ==========================================

        imagen, cantidad = crear_composicion(
            geometria,
            anio
        )

        if imagen is None:

            raise RuntimeError(
                f"No existen imagenes para {anio}."
            )

        print(f"Imagenes Sentinel-2: {cantidad}")

        imagen_preparada = preparar_imagen(
            imagen
        )

        datos, perfil = descargar_bandas(
            imagen_preparada,
            geometria
        )

        clasificacion = clasificar_pixeles(
            datos,
            modelo
        )

        guardar_mapa(
            clasificacion,
            perfil,
            anio
        )

        superficies = calcular_superficies(
            clasificacion,
            perfil,
            anio
        )

        resultados.extend(superficies)

        # Guardar avances despues de cada anio.

        guardar_superficies(resultados)

        del datos
        del clasificacion

        print(
            f"\nAnio {anio} procesado correctamente."
        )

    # ==========================================
    # GUARDAR RESULTADOS FINALES
    # ==========================================

    guardar_superficies(resultados)

    print("\n" + "=" * 60)
    print("RESUMEN FINAL")
    print("=" * 60)

    print(f"Periodos procesados: {len(ANIOS)}")

    print(f"Registros de superficie: {len(resultados)}")

    print(f"Carpeta de mapas: {CARPETA_MAPAS}")

    for anio in ANIOS:

        ruta = (
            CARPETA_MAPAS /
            f"clasificacion_{anio}.tif"
        )

        estado = (
            "Disponible"
            if ruta.exists()
            else "Pendiente"
        )

        print(f"Mapa {anio}: {estado}")

    print("\n" + "=" * 60)
    print("CLASIFICACION FINALIZADA CORRECTAMENTE")
    print("=" * 60)


# ==================================================
# 10. EJECUCION PRINCIPAL
# ==================================================

if __name__ == "__main__":

    main()