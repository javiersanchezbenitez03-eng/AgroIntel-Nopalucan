import math
import ee
from pipelines.extraccion_gee import conectar_gee, obtener_limite_municipal
from pipelines.indices_espectrales import eliminar_nubes, calcular_indices

BANDAS = ["B2", "B3", "B4", "B8", "B11", "B12"]
VARIABLES = BANDAS + ["NDVI", "NDMI", "NDWI"]


def obtener_datos_punto(latitud, longitud, anio):
    if anio not in (2024, 2025, 2026):
        raise ValueError("Periodo no disponible.")
    if not (-90 <= latitud <= 90 and -180 <= longitud <= 180):
        raise ValueError("Coordenadas invalidas.")
    if not conectar_gee():
        raise RuntimeError("No se pudo conectar con Earth Engine.")
    municipio = obtener_limite_municipal()
    if municipio is None:
        raise RuntimeError("No se encontro el municipio.")
    punto = ee.Geometry.Point([longitud, latitud])
    if not municipio.contains(punto, ee.ErrorMargin(1)).getInfo():
        raise ValueError("El punto esta fuera de Nopalucan.")

    coleccion = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(municipio)
        .filterDate(f"{anio}-01-01", f"{anio + 1}-01-01")
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40))
        .map(eliminar_nubes)
    )
    if coleccion.size().getInfo() == 0:
        raise ValueError("No hay imagenes para el periodo.")
    imagen = coleccion.median().select(BANDAS).multiply(0.0001)
    imagen = calcular_indices(imagen).select(VARIABLES).clip(municipio)
    datos = imagen.reduceRegion(
        reducer=ee.Reducer.first(), geometry=punto, scale=20,
        maxPixels=10000
    ).getInfo()
    if any(datos.get(k) is None or not math.isfinite(datos[k]) for k in VARIABLES):
        raise ValueError("No hay datos espectrales validos para este punto.")
    return {k: float(datos[k]) for k in VARIABLES}


if __name__ == "__main__":
    import json
    import pandas as pd
    import joblib
    from pathlib import Path

    base = Path(__file__).resolve().parent.parent
    df = pd.read_csv(base / "resultados" / "dataset_agrointel.csv")
    muestra = df[df["clase"] == 2].iloc[0]
    lat, lon = float(muestra["latitud"]), float(muestra["longitud"])
    print(f"Punto de prueba: {lat}, {lon}; periodo: 2025")
    datos = obtener_datos_punto(lat, lon, 2025)
    print(json.dumps(datos, indent=4))
    modelo = joblib.load(base / "modelos" / "random_forest_agrointel.pkl")
    entrada = pd.DataFrame([datos], columns=VARIABLES)
    print("Clase predicha:", modelo.predict(entrada)[0])
    print("Probabilidades:", dict(zip(modelo.classes_.tolist(), modelo.predict_proba(entrada)[0].tolist())))
