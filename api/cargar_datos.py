import json
from pathlib import Path

import pandas as pd

from api.database import SessionLocal
from api.models import EstadisticaIndice, MetricaModelo


# ==================================================
# 1. CONFIGURACION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RESULTADOS = BASE_DIR / "resultados"

ARCHIVO_INDICES = RESULTADOS / "estadisticas_indices.csv"

ARCHIVO_METRICAS_V1 = (
    RESULTADOS / "metricas_random_forest.json"
)

ARCHIVO_METRICAS_V2 = (
    RESULTADOS / "metricas_random_forest_v2.json"
)


# ==================================================
# 2. CARGAR ESTADISTICAS SATELITALES
# ==================================================

def cargar_estadisticas(db):

    print("\nCARGANDO ESTADISTICAS SATELITALES")
    print("-" * 55)

    datos = pd.read_csv(ARCHIVO_INDICES)

    for _, fila in datos.iterrows():

        anio = int(fila["anio"])

        registro = (
            db.query(EstadisticaIndice)
            .filter(EstadisticaIndice.anio == anio)
            .first()
        )

        valores = {
            "anio": anio,
            "imagenes": int(fila["imagenes"]),
            "NDVI": float(fila["NDVI"]),
            "NDMI": float(fila["NDMI"]),
            "NDWI": float(fila["NDWI"]),
            "NDBI": float(fila["NDBI"])
        }

        if registro is None:

            registro = EstadisticaIndice(**valores)

            db.add(registro)

            print(f"Anio {anio}: insertado correctamente")

        else:

            for campo, valor in valores.items():
                setattr(registro, campo, valor)

            print(f"Anio {anio}: actualizado correctamente")

    print(f"Total de periodos procesados: {len(datos)}")


# ==================================================
# 3. CARGAR METRICAS RANDOM FOREST
# ==================================================

def cargar_metrica(db, archivo, version):

    with open(archivo, "r", encoding="utf-8") as f:

        datos = json.load(f)

    registro = (
        db.query(MetricaModelo)
        .filter(
            MetricaModelo.nombre_modelo == "Random Forest",
            MetricaModelo.version == version
        )
        .first()
    )

    muestras_prueba = int(
        datos["classification_report"]["macro avg"]["support"]
    )

    # Informacion adicional del entrenamiento

    parametros = {
        "variables": datos.get("variables", []),
        "semilla": datos.get("semilla"),
        "tipo_evaluacion": datos.get("tipo_evaluacion"),
        "numero_arboles": datos.get(
            "numero_arboles",
            datos.get("mejores_parametros", {}).get(
                "n_estimators"
            )
        ),
        "tamano_bloque_grados": datos.get(
            "tamano_bloque_grados"
        ),
        "mejores_parametros": datos.get(
            "mejores_parametros", {}
        ),
        "f1_macro_validacion": datos.get(
            "f1_macro_validacion"
        ),
        "classification_report": datos.get(
            "classification_report", {}
        ),
        "matriz_confusion": datos.get(
            "matriz_confusion", []
        )
    }

    valores = {
        "nombre_modelo": "Random Forest",
        "version": version,
        "accuracy": float(datos["accuracy"]),
        "balanced_accuracy": float(
            datos["balanced_accuracy"]
        ),
        "f1_macro": float(datos["f1_macro"]),
        "f1_weighted": float(datos["f1_weighted"]),
        "muestras_entrenamiento": datos.get(
            "numero_muestras_entrenamiento"
        ),
        "muestras_prueba": muestras_prueba,
        "parametros": parametros
    }

    if registro is None:

        registro = MetricaModelo(**valores)

        db.add(registro)

        print(f"Random Forest {version}: insertado")

    else:

        for campo, valor in valores.items():
            setattr(registro, campo, valor)

        print(f"Random Forest {version}: actualizado")

    print(f"Accuracy: {datos['accuracy']:.4f}")
    print(f"F1 Macro: {datos['f1_macro']:.4f}")
    print(f"Muestras de prueba: {muestras_prueba}")
    print()


# ==================================================
# 4. PROCESO PRINCIPAL
# ==================================================

def cargar_datos():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("IMPORTACION DE RESULTADOS A POSTGRESQL")
    print("=" * 55)

    db = SessionLocal()

    try:

        cargar_estadisticas(db)

        print("\nCARGANDO METRICAS DEL MODELO")
        print("-" * 55)

        cargar_metrica(
            db,
            ARCHIVO_METRICAS_V1,
            "V1"
        )

        cargar_metrica(
            db,
            ARCHIVO_METRICAS_V2,
            "V2"
        )

        db.commit()

        total_estadisticas = (
            db.query(EstadisticaIndice).count()
        )

        total_metricas = (
            db.query(MetricaModelo).count()
        )

        print("=" * 55)
        print("RESUMEN DE IMPORTACION")
        print("=" * 55)

        print(
            f"Estadisticas satelitales: {total_estadisticas}"
        )

        print(
            f"Metricas de modelos: {total_metricas}"
        )

        print("\nDATOS IMPORTADOS CORRECTAMENTE")

        return True

    except Exception as error:

        db.rollback()

        print("\nERROR DURANTE LA IMPORTACION")
        print(error)

        return False

    finally:

        db.close()


# ==================================================
# 5. EJECUCION
# ==================================================

if __name__ == "__main__":

    if not cargar_datos():
        raise SystemExit(1)