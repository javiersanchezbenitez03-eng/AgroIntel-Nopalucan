
import os
from pathlib import Path

import boto3
from dotenv import load_dotenv
from botocore.exceptions import BotoCoreError, ClientError

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
S3_BUCKET = os.getenv("S3_BUCKET")


def obtener_cliente_s3():
    return boto3.client("s3", region_name=AWS_REGION)


def verificar_conexion():
    cliente = obtener_cliente_s3()
    cliente.head_bucket(Bucket=S3_BUCKET)

    print("Conexion exitosa con Amazon S3")
    print(f"Bucket: {S3_BUCKET}")
    print(f"Region configurada: {AWS_REGION}")


def subir_archivo(ruta_local, clave_s3):
    cliente = obtener_cliente_s3()
    cliente.upload_file(str(ruta_local), S3_BUCKET, clave_s3)

    print(f"Archivo subido: {clave_s3}")

    return f"s3://{S3_BUCKET}/{clave_s3}"


def descargar_archivo(clave_s3, ruta_local):
    cliente = obtener_cliente_s3()

    ruta_local = Path(ruta_local)
    ruta_local.parent.mkdir(parents=True, exist_ok=True)

    cliente.download_file(
        S3_BUCKET,
        clave_s3,
        str(ruta_local)
    )

    print(f"Archivo descargado: {ruta_local}")


def listar_archivos(prefijo=""):
    cliente = obtener_cliente_s3()
    paginador = cliente.get_paginator("list_objects_v2")

    archivos = []

    for pagina in paginador.paginate(
        Bucket=S3_BUCKET,
        Prefix=prefijo
    ):
        for objeto in pagina.get("Contents", []):
            archivos.append(objeto["Key"])

    return archivos


if __name__ == "__main__":
    try:
        print("=" * 50)
        print("AGROINTEL-NOPALUCAN")
        print("Prueba de conexion con Amazon S3")
        print("=" * 50)

        verificar_conexion()

        print("\nContenido del bucket:")

        for archivo in listar_archivos():
            print(f" - {archivo}")

    except (ClientError, BotoCoreError) as error:
        print(f"Error de AWS: {error}")
        raise SystemExit(1)
