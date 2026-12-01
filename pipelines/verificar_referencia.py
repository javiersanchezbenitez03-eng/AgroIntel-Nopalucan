
import ee

from pipelines.extraccion_gee import (
    conectar_gee,
    obtener_limite_municipal
)


def main():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("VERIFICACION DE DATOS DE REFERENCIA")
    print("=" * 55)

    if not conectar_gee():
        return

    geometria = obtener_limite_municipal()

    if geometria is None:
        return

    print("\nConsultando ESA WorldCover 2021...")

    worldcover = (
        ee.ImageCollection("ESA/WorldCover/v200")
        .first()
        .select("Map")
        .clip(geometria)
    )

    histograma = worldcover.reduceRegion(
        reducer=ee.Reducer.frequencyHistogram(),
        geometry=geometria,
        scale=20,
        maxPixels=1e9,
        tileScale=4
    ).getInfo()

    clases = histograma.get("Map", {})

    print("\nCLASES ENCONTRADAS:")

    for codigo, cantidad in sorted(
        clases.items(),
        key=lambda x: int(x[0])
    ):
        print(f"Clase {codigo}: {cantidad:.0f} pixeles")

    print("\nVerificacion terminada correctamente.")


if __name__ == "__main__":
    main()
