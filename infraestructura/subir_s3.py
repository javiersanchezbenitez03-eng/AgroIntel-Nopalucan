
import os
import mimetypes
from pathlib import Path

import boto3
from dotenv import load_dotenv
from botocore.exceptions import ClientError, NoCredentialsError


# ==========================================
# CONFIGURACION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env", override=True)

BUCKET = os.getenv("S3_BUCKET")
REGION = os.getenv("AWS_REGION", "us-east-1")

ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
SESSION_TOKEN = os.getenv("AWS_SESSION_TOKEN")

if not all([BUCKET, ACCESS_KEY, SECRET_KEY, SESSION_TOKEN]):
    raise RuntimeError(
        "Faltan credenciales AWS o configuracion del bucket en .env"
    )


# ==========================================
# CONEXION S3
# ==========================================

s3 = boto3.client(
    "s3",
    region_name=REGION,
    aws_access_key_id=ACCESS_KEY,
    aws_secret_access_key=SECRET_KEY,
    aws_session_token=SESSION_TOKEN
)


# ==========================================
# ARCHIVOS SELECCIONADOS
# ==========================================

ARCHIVOS = {

    # MODELOS
    "modelos/random_forest_agrointel.pkl":
        "modelos/random_forest_agrointel.pkl",

    "modelos/random_forest_v2.pkl":
        "modelos/random_forest_v2.pkl",

    # DATASET PROCESADO
    "resultados/dataset_agrointel.csv":
        "silver/dataset_agrointel.csv",

    # ESTADISTICAS
    "resultados/estadisticas_indices.csv":
        "gold/estadisticas_indices.csv",

    "resultados/superficies_clasificacion.csv":
        "gold/superficies_clasificacion.csv",

    # METRICAS
    "resultados/metricas_random_forest.json":
        "resultados/metricas_random_forest.json",

    "resultados/metricas_random_forest_v2.json":
        "resultados/metricas_random_forest_v2.json",

    "resultados/matriz_confusion.csv":
        "resultados/matriz_confusion.csv",

    "resultados/matriz_confusion_v2.csv":
        "resultados/matriz_confusion_v2.csv",

    # ANALISIS ESPECTRAL
    "resultados/analisis_espectral_agua.csv":
        "resultados/analisis_espectral_agua.csv",

    "resultados/auditoria_agua.csv":
        "resultados/auditoria_agua.csv",

    "resultados/comparacion_espectral.csv":
        "resultados/comparacion_espectral.csv",

    "resultados/importancia_variables.csv":
        "resultados/importancia_variables.csv",

    "resultados/importancia_variables_v2.csv":
        "resultados/importancia_variables_v2.csv",

    # MAPAS SATELITALES
    "resultados/mapas/clasificacion_2024.tif":
        "resultados/mapas/clasificacion_2024.tif",

    "resultados/mapas/clasificacion_2025.tif":
        "resultados/mapas/clasificacion_2025.tif",

    "resultados/mapas/clasificacion_2026.tif":
        "resultados/mapas/clasificacion_2026.tif",
}


# ==========================================
# SUBIR ARCHIVOS
# ==========================================

def subir_archivos():

    print("=" * 60)
    print("AGROINTEL-NOPALUCAN")
    print("CARGA DE ARCHIVOS A AMAZON S3")
    print("=" * 60)

    subidos = 0
    faltantes = 0
    errores = 0

    s3.head_bucket(Bucket=BUCKET)

    for archivo, destino in ARCHIVOS.items():

        ruta = BASE_DIR / archivo

        if not ruta.is_file():
            print(f"\nNO ENCONTRADO: {archivo}")
            faltantes += 1
            continue

        try:

            content_type, _ = mimetypes.guess_type(str(ruta))

            opciones = {}

            if content_type:
                opciones["ContentType"] = content_type

            print(f"\nSubiendo: {archivo}")

            s3.upload_file(
                str(ruta),
                BUCKET,
                destino,
                ExtraArgs=opciones
            )

            print(f"Correcto: {destino}")

            subidos += 1

        except ClientError as error:

            print(f"ERROR: {archivo}")
            print(error)
            errores += 1

    # ======================================
    # RESUMEN
    # ======================================

    print("\n" + "=" * 60)
    print("RESUMEN DE CARGA")
    print("=" * 60)

    print(f"Archivos subidos: {subidos}")
    print(f"Archivos faltantes: {faltantes}")
    print(f"Errores: {errores}")

    print("\nVERIFICANDO ARCHIVOS EN S3...")

    respuesta = s3.list_objects_v2(
        Bucket=BUCKET
    )

    for objeto in respuesta.get("Contents", []):
        print(
            objeto["Key"],
            "|",
            objeto["Size"],
            "bytes"
        )

    print("\nPROCESO FINALIZADO")

    if errores:
        raise SystemExit(1)


if __name__ == "__main__":

    try:
        subir_archivos()

    except NoCredentialsError:
        print("ERROR: Credenciales AWS no disponibles")

    except ClientError as error:
        print("ERROR DE AWS:")
        print(error)
