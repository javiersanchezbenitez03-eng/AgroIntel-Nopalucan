from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    DateTime,
    JSON,
    func,
    UniqueConstraint
)

from api.database import Base, engine


# ==================================================
# 1. TABLA DE PREDICCIONES
# ==================================================

class Prediccion(Base):

    __tablename__ = "predicciones"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    fecha_prediccion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    B2 = Column(Float, nullable=False)
    B3 = Column(Float, nullable=False)
    B4 = Column(Float, nullable=False)
    B8 = Column(Float, nullable=False)
    B11 = Column(Float, nullable=False)
    B12 = Column(Float, nullable=False)

    NDVI = Column(Float, nullable=False)
    NDMI = Column(Float, nullable=False)
    NDWI = Column(Float, nullable=False)

    clase_predicha = Column(
        Integer,
        nullable=False
    )

    nombre_clase = Column(
        String(100),
        nullable=False
    )

    probabilidades = Column(
        JSON,
        nullable=False
    )

    version_modelo = Column(
        String(20),
        default="V1",
        nullable=False
    )


# ==================================================
# 2. TABLA DE ESTADISTICAS SATELITALES
# ==================================================

class EstadisticaIndice(Base):

    __tablename__ = "estadisticas_indices"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    anio = Column(
        Integer,
        unique=True,
        nullable=False
    )

    imagenes = Column(
        Integer,
        nullable=False
    )

    NDVI = Column(Float, nullable=False)
    NDMI = Column(Float, nullable=False)
    NDWI = Column(Float, nullable=False)
    NDBI = Column(Float, nullable=False)

    fecha_registro = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


# ==================================================
# 3. TABLA DE METRICAS DEL MODELO
# ==================================================

class MetricaModelo(Base):

    __tablename__ = "metricas_modelo"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    nombre_modelo = Column(
        String(100),
        nullable=False
    )

    version = Column(
        String(20),
        nullable=False
    )

    accuracy = Column(Float, nullable=False)

    balanced_accuracy = Column(
        Float,
        nullable=False
    )

    f1_macro = Column(Float, nullable=False)

    f1_weighted = Column(Float, nullable=False)

    muestras_entrenamiento = Column(Integer)

    muestras_prueba = Column(Integer)

    parametros = Column(JSON)

    fecha_registro = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "nombre_modelo",
            "version",
            name="uq_modelo_version"
        ),
    )


# ==================================================
# 4. CREACION AUTOMATICA DE TABLAS
# ==================================================

def crear_tablas():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("CREACION DE TABLAS POSTGRESQL")
    print("=" * 55)

    Base.metadata.create_all(bind=engine)

    print("\nTablas disponibles:")

    for tabla in Base.metadata.sorted_tables:
        print(f" - {tabla.name}")

    print("\nTABLAS CREADAS CORRECTAMENTE")


# ==================================================
# 5. EJECUCION PRINCIPAL
# ==================================================

if __name__ == "__main__":

    crear_tablas()