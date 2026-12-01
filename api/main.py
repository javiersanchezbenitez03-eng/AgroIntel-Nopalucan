# ==========================================
# IMPORTACIONES
# ==========================================

from pathlib import Path
import logging

import joblib
import pandas as pd

from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    Query
)

from fastapi.responses import FileResponse

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field

from sqlalchemy import text
from sqlalchemy.orm import Session

from api.database import get_db

from api.models import (
    Prediccion,
    EstadisticaIndice,
    MetricaModelo
)


# ==========================================
# CONFIGURACION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

ARCHIVO_MODELO = (
    BASE_DIR /
    "modelos" /
    "random_forest_agrointel.pkl"
)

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

VERSION_MODELO = "V1"

logger = logging.getLogger(__name__)


# ==========================================
# CARGAR MODELO
# ==========================================

if not ARCHIVO_MODELO.exists():

    raise FileNotFoundError(
        f"No se encontro el modelo: {ARCHIVO_MODELO}"
    )

modelo = joblib.load(ARCHIVO_MODELO)


# ==========================================
# CREAR API
# ==========================================

app = FastAPI(
    title="AgroIntel-Nopalucan API",
    description=(
        "Sistema inteligente de clasificacion de uso "
        "de suelo y monitoreo agricola mediante "
        "Sentinel-2, Random Forest y PostgreSQL."
    ),
    version="2.0.0"
)


# ==========================================
# CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# ESTRUCTURA DE ENTRADA
# ==========================================

class DatosSatelitales(BaseModel):

    B2: float = Field(allow_inf_nan=False)
    B3: float = Field(allow_inf_nan=False)
    B4: float = Field(allow_inf_nan=False)
    B8: float = Field(allow_inf_nan=False)
    B11: float = Field(allow_inf_nan=False)
    B12: float = Field(allow_inf_nan=False)

    NDVI: float = Field(
        ge=-1, le=1, allow_inf_nan=False
    )

    NDMI: float = Field(
        ge=-1, le=1, allow_inf_nan=False
    )

    NDWI: float = Field(
        ge=-1, le=1, allow_inf_nan=False
    )


# ==========================================
# FUNCIONES DE SERIALIZACION
# ==========================================

def serializar_prediccion(registro):

    return {
        "id": registro.id,
        "fecha_prediccion": registro.fecha_prediccion,
        "variables": {
            variable: getattr(registro, variable)
            for variable in VARIABLES
        },
        "clase_predicha": registro.clase_predicha,
        "nombre_clase": registro.nombre_clase,
        "probabilidades": registro.probabilidades,
        "version_modelo": registro.version_modelo
    }


def serializar_estadistica(registro):

    return {
        "id": registro.id,
        "anio": registro.anio,
        "imagenes": registro.imagenes,
        "NDVI": registro.NDVI,
        "NDMI": registro.NDMI,
        "NDWI": registro.NDWI,
        "NDBI": registro.NDBI
    }


def serializar_metrica(registro):

    return {
        "id": registro.id,
        "nombre_modelo": registro.nombre_modelo,
        "version": registro.version,
        "accuracy": registro.accuracy,
        "balanced_accuracy": registro.balanced_accuracy,
        "f1_macro": registro.f1_macro,
        "f1_weighted": registro.f1_weighted,
        "muestras_entrenamiento": (
            registro.muestras_entrenamiento
        ),
        "muestras_prueba": registro.muestras_prueba,
        "parametros": registro.parametros
    }


# ==========================================
# RUTA PRINCIPAL
# ==========================================

@app.get("/", tags=["Sistema"])
def inicio():

    return {
        "proyecto": "AgroIntel-Nopalucan",
        "estado": "API funcionando",
        "version": "2.0.0",
        "modelo": "Random Forest V1",
        "base_datos": "PostgreSQL",
        "municipio": "Nopalucan, Puebla",
        "periodo_analisis": "2024-2026"
    }


# ==========================================
# VERIFICAR ESTADO
# ==========================================

@app.get("/health", tags=["Sistema"])
def verificar_estado(
    db: Session = Depends(get_db)
):

    try:

        db.execute(text("SELECT 1"))

        return {
            "estado": "activo",
            "modelo_cargado": modelo is not None,
            "archivo_modelo": ARCHIVO_MODELO.name,
            "base_datos": "PostgreSQL",
            "conexion_base_datos": True
        }

    except Exception:

        logger.exception("Error de conexion PostgreSQL")

        raise HTTPException(
            status_code=503,
            detail={
                "estado": "degradado",
                "modelo_cargado": modelo is not None,
                "conexion_base_datos": False
            }
        )


# ==========================================
# INFORMACION DEL MODELO
# ==========================================

@app.get("/modelo", tags=["Modelo"])
def informacion_modelo():

    return {
        "nombre": "Random Forest",
        "version": VERSION_MODELO,
        "accuracy": 0.7731,
        "f1_macro": 0.5948,
        "variables": VARIABLES,
        "clases": CLASES
    }


# ==========================================
# REALIZAR Y GUARDAR PREDICCION
# ==========================================

@app.post("/predecir", tags=["Predicciones"])
def predecir(
    datos: DatosSatelitales,
    db: Session = Depends(get_db)
):

    try:

        entrada = pd.DataFrame(
            [datos.model_dump()],
            columns=VARIABLES
        )

        prediccion = int(
            modelo.predict(entrada)[0]
        )

        probabilidades = modelo.predict_proba(
            entrada
        )[0]

        resultado_probabilidades = {
            CLASES[int(clase)]: round(
                float(probabilidad), 4
            )
            for clase, probabilidad in zip(
                modelo.classes_,
                probabilidades
            )
        }

        # Guardar prediccion en PostgreSQL

        registro = Prediccion(
            **datos.model_dump(),
            clase_predicha=prediccion,
            nombre_clase=CLASES[prediccion],
            probabilidades=resultado_probabilidades,
            version_modelo=VERSION_MODELO
        )

        db.add(registro)
        db.commit()
        db.refresh(registro)

        return {
            "id": registro.id,
            "proyecto": "AgroIntel-Nopalucan",
            "clase_predicha": prediccion,
            "nombre_clase": CLASES[prediccion],
            "probabilidades": resultado_probabilidades,
            "version_modelo": VERSION_MODELO,
            "fecha_prediccion": registro.fecha_prediccion,
            "guardado_en_postgresql": True
        }

    except Exception:

        db.rollback()

        logger.exception("Error al realizar prediccion")

        raise HTTPException(
            status_code=500,
            detail="Error al realizar o guardar la prediccion"
        )


# ==========================================
# HISTORIAL DE PREDICCIONES
# ==========================================

@app.get("/predicciones", tags=["Predicciones"])
def consultar_predicciones(
    limite: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db)
):

    registros = (
        db.query(Prediccion)
        .order_by(Prediccion.id.desc())
        .limit(limite)
        .all()
    )

    return {
        "total": db.query(Prediccion).count(),
        "registros_devueltos": len(registros),
        "predicciones": [
            serializar_prediccion(registro)
            for registro in registros
        ]
    }


# ==========================================
# CONSULTAR TODAS LAS ESTADISTICAS
# ==========================================

@app.get("/estadisticas", tags=["Analisis satelital"])
def consultar_estadisticas(
    db: Session = Depends(get_db)
):

    registros = (
        db.query(EstadisticaIndice)
        .order_by(EstadisticaIndice.anio.asc())
        .all()
    )

    return {
        "total": len(registros),
        "estadisticas": [
            serializar_estadistica(registro)
            for registro in registros
        ]
    }


# ==========================================
# CONSULTAR ESTADISTICAS POR ANIO
# ==========================================

@app.get(
    "/estadisticas/{anio}",
    tags=["Analisis satelital"]
)
def consultar_estadistica_anual(
    anio: int,
    db: Session = Depends(get_db)
):

    registro = (
        db.query(EstadisticaIndice)
        .filter(EstadisticaIndice.anio == anio)
        .first()
    )

    if registro is None:

        raise HTTPException(
            status_code=404,
            detail=f"No existen estadisticas para {anio}"
        )

    return serializar_estadistica(registro)


# ==========================================
# CONSULTAR PERIODOS DISPONIBLES
# ==========================================

@app.get("/periodos", tags=["Analisis satelital"])
def consultar_periodos(
    db: Session = Depends(get_db)
):

    registros = (
        db.query(EstadisticaIndice.anio)
        .order_by(EstadisticaIndice.anio.asc())
        .all()
    )

    return {
        "periodos": [
            registro[0]
            for registro in registros
        ]
    }


# ==========================================
# CONSULTAR METRICAS DEL MODELO
# ==========================================

@app.get("/modelo/metricas", tags=["Modelo"])
def consultar_metricas(
    db: Session = Depends(get_db)
):

    registros = (
        db.query(MetricaModelo)
        .order_by(MetricaModelo.version.asc())
        .all()
    )

    return {
        "modelo_seleccionado": VERSION_MODELO,
        "total": len(registros),
        "metricas": [
            serializar_metrica(registro)
            for registro in registros
        ]
    }
# ==========================================
# CONFIGURACION DE RESULTADOS SATELITALES
# ==========================================

ARCHIVO_SUPERFICIES = (
    BASE_DIR /
    "resultados" /
    "superficies_clasificacion.csv"
)

CARPETA_MAPAS = (
    BASE_DIR /
    "resultados" /
    "mapas"
)


# ==========================================
# CONSULTAR TODAS LAS SUPERFICIES
# ==========================================

@app.get(
    "/superficies",
    tags=["Clasificacion satelital"]
)
def consultar_superficies():

    if not ARCHIVO_SUPERFICIES.exists():

        raise HTTPException(
            status_code=404,
            detail="No existe el archivo de superficies"
        )

    datos = pd.read_csv(ARCHIVO_SUPERFICIES)

    return {
        "proyecto": "AgroIntel-Nopalucan",
        "total_registros": len(datos),
        "superficies": datos.to_dict(
            orient="records"
        )
    }


# ==========================================
# CONSULTAR SUPERFICIES POR ANIO
# ==========================================

@app.get(
    "/superficies/{anio}",
    tags=["Clasificacion satelital"]
)
def consultar_superficie_anual(anio: int):

    if anio not in [2024, 2025, 2026]:

        raise HTTPException(
            status_code=400,
            detail="Anio no disponible"
        )

    if not ARCHIVO_SUPERFICIES.exists():

        raise HTTPException(
            status_code=404,
            detail="Archivo de superficies no encontrado"
        )

    datos = pd.read_csv(ARCHIVO_SUPERFICIES)

    resultado = datos[
        datos["anio"] == anio
    ]

    if resultado.empty:

        raise HTTPException(
            status_code=404,
            detail=f"No hay resultados para {anio}"
        )

    return {
        "anio": anio,
        "total_clases": len(resultado),
        "superficies": resultado.to_dict(
            orient="records"
        )
    }


# ==========================================
# DESCARGAR MAPA SATELITAL
# ==========================================

@app.get(
    "/clasificacion/{anio}",
    tags=["Clasificacion satelital"]
)
def descargar_clasificacion(anio: int):

    if anio not in [2024, 2025, 2026]:

        raise HTTPException(
            status_code=400,
            detail="Anio no disponible"
        )

    archivo = (
        CARPETA_MAPAS /
        f"clasificacion_{anio}.tif"
    )

    if not archivo.exists():

        raise HTTPException(
            status_code=404,
            detail=f"No existe el mapa de {anio}"
        )

    return FileResponse(
        path=archivo,
        media_type="image/tiff",
        filename=f"clasificacion_{anio}.tif"
    )


# ==========================================
# COMPARACION DE LOS TRES PERIODOS
# ==========================================

@app.get(
    "/comparacion",
    tags=["Clasificacion satelital"]
)
def comparar_periodos():

    if not ARCHIVO_SUPERFICIES.exists():

        raise HTTPException(
            status_code=404,
            detail="Archivo de superficies no encontrado"
        )

    datos = pd.read_csv(ARCHIVO_SUPERFICIES)

    comparacion = datos.pivot(
        index="clase",
        columns="anio",
        values="hectareas"
    )

    comparacion = comparacion.fillna(0)

    return {
        "proyecto": "AgroIntel-Nopalucan",
        "periodos": [2024, 2025, 2026],
        "comparacion": comparacion.reset_index().to_dict(
            orient="records"
        )
    }

# ==================================================
# PREDICCION GEOGRAFICA POR COORDENADAS
# ==================================================

class DatosGeograficos(BaseModel):

    latitud: float = Field(ge=-90, le=90)
    longitud: float = Field(ge=-180, le=180)
    anio: int = Field(ge=2024, le=2026)


@app.post(
    "/predecir/geografica",
    tags=["Predicciones"]
)
def predecir_geografica(
    datos: DatosGeograficos,
    db: Session = Depends(get_db)
):

    try:

        from pipelines.prediccion_geografica import (
            obtener_datos_punto
        )

        variables = obtener_datos_punto(
            datos.latitud,
            datos.longitud,
            datos.anio
        )

        entrada = DatosSatelitales(**variables)

        resultado = predecir(entrada, db)

        return {
            **resultado,
            "modalidad": "geografica",
            "latitud": datos.latitud,
            "longitud": datos.longitud,
            "anio": datos.anio,
            "variables": variables
        }

    except HTTPException:
        raise

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception(
            "Error en prediccion geografica"
        )

        raise HTTPException(
            status_code=503,
            detail="No se pudo obtener o procesar "
                   "la informacion satelital."
        )