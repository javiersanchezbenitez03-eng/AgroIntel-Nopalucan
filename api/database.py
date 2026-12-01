import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, declarative_base


# ==================================================
# 1. CONFIGURACION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "agrointel")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# ==================================================
# 2. CONEXION POSTGRESQL
# ==================================================

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# ==================================================
# 3. SESIONES DE BASE DE DATOS
# ==================================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# ==================================================
# 4. VERIFICAR CONEXION
# ==================================================

def verificar_conexion():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("CONEXION CON POSTGRESQL")
    print("=" * 55)

    try:

        with engine.connect() as conexion:

            version = conexion.execute(
                text("SELECT version()")
            ).scalar()

            base_datos = conexion.execute(
                text("SELECT current_database()")
            ).scalar()

            print("\nConexion exitosa.")
            print(f"Servidor: {DB_HOST}")
            print(f"Puerto: {DB_PORT}")
            print(f"Base de datos: {base_datos}")
            print(f"Usuario: {DB_USER}")
            print(f"\nVersion: {version}")

        print("\nPOSTGRESQL FUNCIONANDO CORRECTAMENTE")

        return True

    except Exception as error:

        print("\nError de conexion:")
        print(error)

        return False


# ==================================================
# 5. EJECUCION PRINCIPAL
# ==================================================

if __name__ == "__main__":

    if not verificar_conexion():
        raise SystemExit(1)