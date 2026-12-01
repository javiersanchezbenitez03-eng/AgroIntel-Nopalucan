
import ee
import csv
from pathlib import Path
from dotenv import load_dotenv


from pipelines.extraccion_gee import (
    conectar_gee,
    obtener_limite_municipal
)


# ==================================================
# 1. CONFIGURACION DEL PROYECTO
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

CARPETA_RESULTADOS = BASE_DIR / "resultados"

CARPETA_RESULTADOS.mkdir(
    parents=True,
    exist_ok=True
)

ARCHIVO_CSV = (
    CARPETA_RESULTADOS /
    "dataset_agrointel.csv"
)

ARCHIVO_TEMPORAL = (
    CARPETA_RESULTADOS /
    "dataset_agrointel.tmp"
)

ANIO_REFERENCIA = 2021

ESCALA = 20

TAMANO_BLOQUE = 1000

MUESTRAS_POR_CLASE = 2000

BANDAS = [
    "B2",
    "B3",
    "B4",
    "B8",
    "B11",
    "B12"
]

INDICES = [
    "NDVI",
    "NDMI",
    "NDWI",
    "NDBI"
]

VARIABLES = BANDAS + INDICES

CAMPOS_CSV = (
    VARIABLES +
    ["clase", "longitud", "latitud"]
)

NOMBRES_CLASES = {
    0: "Agua",
    1: "Vegetacion_natural",
    2: "Agricultura",
    3: "Zona_urbana",
    4: "Suelo_desnudo"
}


# ==================================================
# 2. PREPARAR IMAGEN SENTINEL-2
# ==================================================

def obtener_imagen_sentinel(geometria):

    print("\nConsultando Sentinel-2...")

    coleccion = (
        ee.ImageCollection(
            "COPERNICUS/S2_SR_HARMONIZED"
        )
        .filterBounds(geometria)
        .filterDate(
            f"{ANIO_REFERENCIA}-01-01",
            f"{ANIO_REFERENCIA + 1}-01-01"
        )
        .filter(
            ee.Filter.lt(
                "CLOUDY_PIXEL_PERCENTAGE",
                40
            )
        )
    )

    cantidad = coleccion.size().getInfo()

    print(f"Imagenes disponibles: {cantidad}")

    if cantidad == 0:

        raise RuntimeError(
            "No existen imagenes Sentinel-2 "
            "para el periodo de referencia."
        )

    # Eliminar nubes, sombras y pixeles no validos.
    def limpiar_nubes(imagen):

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

    coleccion = coleccion.map(limpiar_nubes)

    # Composicion mediana.
    composicion = (
        coleccion
        .median()
        .select(BANDAS)
    )

    # Convertir reflectancia escalada a valores 0-1.
    composicion = composicion.multiply(0.0001)

    print("Composicion Sentinel-2 preparada.")

    return composicion


# ==================================================
# 3. CALCULAR INDICES ESPECTRALES
# ==================================================

def calcular_indices(imagen):

    ndvi = (
        imagen.normalizedDifference(
            ["B8", "B4"]
        )
        .rename("NDVI")
    )

    ndmi = (
        imagen.normalizedDifference(
            ["B8", "B11"]
        )
        .rename("NDMI")
    )

    ndwi = (
        imagen.normalizedDifference(
            ["B3", "B8"]
        )
        .rename("NDWI")
    )

    ndbi = (
        imagen.normalizedDifference(
            ["B11", "B8"]
        )
        .rename("NDBI")
    )

    return imagen.addBands([
        ndvi,
        ndmi,
        ndwi,
        ndbi
    ])


# ==================================================
# 4. OBTENER ETIQUETAS WORLDCOVER
# ==================================================

def obtener_etiquetas(geometria):

    print("\nConsultando ESA WorldCover 2021...")

    worldcover = (
        ee.ImageCollection(
            "ESA/WorldCover/v200"
        )
        .first()
        .select("Map")
        .clip(geometria)
    )

    # Clasificacion agrupada:
    #
    # 80       = Agua
    # 10,20,30 = Vegetacion natural
    # 40       = Agricultura
    # 50       = Zona urbana
    # 60       = Suelo desnudo

    etiquetas = (
        worldcover
        .remap(
            [80, 10, 20, 30, 40, 50, 60],
            [0, 1, 1, 1, 2, 3, 4],
            255
        )
        .rename("clase")
    )

    # Excluir clases no contempladas.

    mascara = etiquetas.neq(255)

    etiquetas = etiquetas.updateMask(mascara)

    print("Etiquetas de referencia preparadas.")

    return etiquetas


# ==================================================
# 5. GENERAR MUESTRAS GEOGRAFICAS
# ==================================================

def generar_muestras(
    imagen,
    etiquetas,
    geometria
):

    print("\nGenerando muestras geograficas...")

    # Calcular los indices una sola vez.
    imagen_completa = calcular_indices(imagen)

    # Seleccionar exclusivamente las variables.
    imagen_completa = imagen_completa.select(
        VARIABLES
    )

    # Agregar las etiquetas.
    imagen_etiquetada = imagen_completa.addBands(
        etiquetas
    )

    # Muestreo estratificado.
    muestras = imagen_etiquetada.stratifiedSample(

        numPoints=MUESTRAS_POR_CLASE,

        classBand="clase",

        region=geometria,

        scale=ESCALA,

        seed=42,

        geometries=True,

        dropNulls=True,

        tileScale=4

    )

    cantidad = muestras.size().getInfo()

    print(f"Muestras obtenidas: {cantidad}")

    if cantidad == 0:

        raise RuntimeError(
            "No se pudieron obtener muestras."
        )

    return muestras


# ==================================================
# 6. MOSTRAR DISTRIBUCION DE CLASES
# ==================================================

def mostrar_resumen(muestras):

    print("\nDISTRIBUCION DE CLASES")

    histograma = (
        muestras
        .aggregate_histogram("clase")
        .getInfo()
    )

    for codigo, cantidad in sorted(
        histograma.items(),
        key=lambda elemento: int(elemento[0])
    ):

        codigo = int(codigo)

        nombre = NOMBRES_CLASES.get(
            codigo,
            "Desconocido"
        )

        print(
            f"{codigo} - {nombre}: "
            f"{cantidad} muestras"
        )


# ==================================================
# 7. EXPORTAR CSV POR BLOQUES
# ==================================================

def exportar_csv(muestras):

    print("\nEXPORTANDO DATASET POR BLOQUES")

    total = muestras.size().getInfo()

    print(f"Total de muestras: {total}")

    if total == 0:

        raise RuntimeError(
            "No existen muestras para exportar."
        )

    procesadas = 0

    # Crear archivo temporal.
    with open(
        ARCHIVO_TEMPORAL,
        "w",
        newline="",
        encoding="utf-8"
    ) as archivo:

        escritor = csv.DictWriter(
            archivo,
            fieldnames=CAMPOS_CSV
        )

        escritor.writeheader()

        # Descargar bloques de 1000.
        for inicio in range(
            0,
            total,
            TAMANO_BLOQUE
        ):

            cantidad = min(
                TAMANO_BLOQUE,
                total - inicio
            )

            print(
                f"\nDescargando bloque: "
                f"{inicio + 1} - {inicio + cantidad}"
            )

            bloque = muestras.toList(
                cantidad,
                inicio
            )

            # Descargar unicamente el bloque actual.
            datos = bloque.getInfo()

            for elemento in datos:

                propiedades = elemento["properties"]

                geometria = elemento.get("geometry")

                coordenadas = (
                    geometria.get("coordinates")
                    if geometria
                    else [None, None]
                )

                fila = {}

                # Variables predictoras y etiqueta.
                for campo in VARIABLES + ["clase"]:

                    fila[campo] = propiedades.get(
                        campo
                    )

                # Conservar ubicacion geografica.
                fila["longitud"] = coordenadas[0]
                fila["latitud"] = coordenadas[1]

                escritor.writerow(fila)

            procesadas += len(datos)

            print(
                f"Progreso: {procesadas}/{total}"
            )

    if procesadas != total:

        raise RuntimeError(
            f"Exportacion incompleta: "
            f"{procesadas}/{total}"
        )

    # Reemplazar el archivo anterior solamente
    # cuando la exportacion haya terminado.
    ARCHIVO_TEMPORAL.replace(ARCHIVO_CSV)

    print("\nDataset exportado correctamente.")

    print(f"Archivo: {ARCHIVO_CSV}")

    print(f"Total de registros: {procesadas}")

    return procesadas


# ==================================================
# 8. EJECUCION PRINCIPAL
# ==================================================

def main():

    print("=" * 55)

    print("AGROINTEL-NOPALUCAN")

    print("GENERACION DEL DATASET DE ENTRENAMIENTO")

    print("=" * 55)

    # Conexion con Earth Engine.
    if not conectar_gee():

        raise RuntimeError(
            "No fue posible conectar con Earth Engine."
        )

    # Obtener limite municipal.
    geometria = obtener_limite_municipal()

    if geometria is None:

        raise RuntimeError(
            "No se pudo obtener el limite municipal."
        )

    # Obtener composicion satelital.
    imagen = obtener_imagen_sentinel(
        geometria
    )

    # Obtener etiquetas.
    etiquetas = obtener_etiquetas(
        geometria
    )

    # Generar muestras.
    muestras = generar_muestras(
        imagen,
        etiquetas,
        geometria
    )

    # Mostrar clases.
    mostrar_resumen(
        muestras
    )

    # Exportar dataset.
    cantidad = exportar_csv(
        muestras
    )

    print("\n" + "=" * 55)

    print("DATASET GENERADO CORRECTAMENTE")

    print(f"Total de registros: {cantidad}")

    print(f"Archivo: {ARCHIVO_CSV}")

    print("=" * 55)


# ==================================================
# 9. INICIO DEL PROGRAMA
# ==================================================

if __name__ == "__main__":

    main()


