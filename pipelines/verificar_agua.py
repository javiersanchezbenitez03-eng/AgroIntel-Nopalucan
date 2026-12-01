
import ee

from pipelines.extraccion_gee import conectar_gee


# ==================================================
# 1. CONFIGURACION DE ZONAS DE AGUA
# ==================================================

ZONAS_AGUA = [
    {
        "nombre": "Bloque 7_3",
        "longitud": -97.76260,
        "latitud": 19.16919
    },
    {
        "nombre": "Bloque 4_5",
        "longitud": -97.82986,
        "latitud": 19.21577
    }
]


# ==================================================
# 2. CONSULTAR DYNAMIC WORLD
# ==================================================

def consultar_zona(zona):

    print("\n" + "-" * 50)

    print(f"CONSULTANDO: {zona['nombre']}")

    punto = ee.Geometry.Point([
        zona["longitud"],
        zona["latitud"]
    ])

    # Analizar un radio de 500 metros.
    region = punto.buffer(500)

    # Consultar Dynamic World durante 2021.
    coleccion = (
        ee.ImageCollection(
            "GOOGLE/DYNAMICWORLD/V1"
        )
        .filterBounds(region)
        .filterDate(
            "2021-01-01",
            "2022-01-01"
        )
    )

    cantidad = coleccion.size().getInfo()

    print(f"Imagenes disponibles: {cantidad}")

    if cantidad == 0:

        print("No existen imagenes disponibles.")

        return

    # Calcular promedio temporal de probabilidad de agua.
    promedio = coleccion.select(
        "water"
    ).mean()

    # Obtener probabilidad media de agua.
    resultado = promedio.reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=region,
        scale=10,
        maxPixels=1e7
    ).getInfo()

    probabilidad = resultado.get("water")

    if probabilidad is not None:

        print(
            "Probabilidad media de agua: "
            f"{probabilidad:.4f}"
        )

        print(
            "Porcentaje: "
            f"{probabilidad * 100:.2f}%"
        )

    else:

        print(
            "No se pudieron obtener valores."
        )


# ==================================================
# 3. EJECUCION PRINCIPAL
# ==================================================

def main():

    print("=" * 55)

    print("AGROINTEL-NOPALUCAN")

    print("VERIFICACION DE MUESTRAS DE AGUA")

    print("=" * 55)

    print("\nConectando con Google Earth Engine...")

    conectar_gee()

    print("\nConexion establecida.")

    for zona in ZONAS_AGUA:

        consultar_zona(zona)

    print("\n" + "=" * 55)

    print("VERIFICACION FINALIZADA")

    print("=" * 55)


# ==================================================
# 4. INICIO
# ==================================================

if __name__ == "__main__":

    main()
