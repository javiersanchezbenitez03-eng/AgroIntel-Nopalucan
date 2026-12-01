# Arquitectura del sistema – AgroIntel-Nopalucan

## 1. Descripción general

AgroIntel-Nopalucan utiliza una arquitectura distribuida que integra servicios de procesamiento geoespacial, aprendizaje automático, almacenamiento en la nube, una API REST y una interfaz web.

El sistema permite analizar imágenes satelitales Sentinel-2, clasificar coberturas del suelo mediante Random Forest y consultar los resultados desde una plataforma web.

La infraestructura se encuentra desplegada en Amazon Web Services (AWS), utilizando una instancia EC2 con Ubuntu como servidor principal.

## 2. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Lenguaje principal de desarrollo |
| Google Earth Engine | Procesamiento y consulta de imágenes satelitales |
| Sentinel-2 | Fuente de información espectral |
| Scikit-learn | Entrenamiento y ejecución de Random Forest |
| FastAPI | Desarrollo de servicios REST |
| Streamlit | Interfaz web del sistema |
| PostgreSQL | Almacenamiento de registros y predicciones |
| Amazon S3 | Almacenamiento de archivos y resultados |
| Amazon EC2 | Infraestructura de ejecución en la nube |
| Ubuntu | Sistema operativo del servidor |

## 3. Componentes de la arquitectura

### 3.1. Procesamiento geoespacial

Google Earth Engine proporciona acceso a imágenes satelitales de la colección Sentinel-2 Surface Reflectance Harmonized.

A partir de estas imágenes se obtienen bandas espectrales e índices utilizados para caracterizar las coberturas terrestres.

Los periodos de análisis implementados comprenden los años 2024, 2025 y 2026.

### 3.2. Procesamiento y aprendizaje automático

Los datos espectrales se procesan mediante pipelines desarrollados en Python.

El modelo Random Forest V1 utiliza nueve variables de entrada para clasificar las siguientes coberturas:

- Agua.
- Vegetación natural.
- Agricultura.
- Zona urbana.
- Suelo desnudo.

El modelo entrenado se almacena como un archivo serializado `.pkl` para utilizarlo posteriormente en las predicciones.

### 3.3. Backend – FastAPI

FastAPI proporciona los servicios REST que permiten la comunicación entre la interfaz web y los componentes del sistema.

Entre sus funciones se encuentran:

- Consultar el estado del sistema.
- Obtener estadísticas de uso del suelo.
- Consultar las métricas del modelo.
- Ejecutar predicciones.
- Realizar predicciones geográficas.
- Consultar el historial de predicciones.
- Obtener información de superficies clasificadas.

El backend se ejecuta mediante Uvicorn en el puerto 8000, utilizando el servicio `agrointel-api`.

### 3.4. Frontend – Streamlit

Streamlit proporciona la interfaz web para interactuar con AgroIntel-Nopalucan.

Permite visualizar información estadística, consultar resultados de clasificación, explorar mapas y realizar predicciones geográficas mediante la selección de puntos dentro del municipio.

El frontend se ejecuta en el puerto 8501 mediante el servicio `agrointel-frontend`.

### 3.5. Base de datos PostgreSQL

PostgreSQL almacena información necesaria para el funcionamiento del sistema.

Entre los registros gestionados se encuentran las predicciones realizadas y los datos relacionados con su consulta y seguimiento.

La conexión se configura mediante variables de entorno para evitar escribir credenciales directamente en el código.

### 3.6. Almacenamiento Amazon S3

Amazon S3 funciona como almacenamiento de objetos para conservar los archivos generados durante el procesamiento.

La estructura lógica del bucket incluye:

- `bronze/`: datos originales.
- `silver/`: datos procesados.
- `gold/`: resultados y datos preparados para análisis.
- `modelos/`: modelos de aprendizaje automático.
- `resultados/`: métricas, estadísticas y productos generados.

### 3.7. Infraestructura Amazon EC2

Amazon EC2 proporciona el servidor Ubuntu donde se ejecutan los componentes principales.

Se utilizan servicios de `systemd` para administrar el inicio automático del backend y frontend.

Esto permite que los servicios se recuperen al iniciar la instancia, sin necesidad de ejecutar manualmente los comandos de arranque en cada ocasión.

## 4. Flujo general de funcionamiento

1. Google Earth Engine proporciona las imágenes satelitales Sentinel-2.
2. Los pipelines de Python extraen y procesan las variables espectrales.
3. Random Forest utiliza las variables para clasificar las coberturas del suelo.
4. Los resultados y modelos se almacenan en los servicios correspondientes.
5. FastAPI recibe las solicitudes de la plataforma.
6. PostgreSQL conserva los registros de las predicciones.
7. Streamlit presenta los resultados al usuario.

## 5. Arquitectura lógica

```mermaid
flowchart TD
    A[Google Earth Engine] --> B[Imágenes Sentinel-2]
    B --> C[Pipelines Python]
    C --> D[Índices espectrales]
    D --> E[Random Forest]
    E --> F[Clasificación del suelo]

    F --> G[FastAPI]
    G --> H[PostgreSQL]
    G --> I[Streamlit]

    C --> J[Amazon S3]
    E --> J
    F --> J

    G --> K[Amazon EC2 - Ubuntu]
    I --> K
```

## 6. Seguridad y configuración

La configuración del sistema utiliza variables de entorno para administrar información sensible y parámetros de conexión.

Entre las medidas implementadas se encuentran:

- Exclusión del archivo `.env` del repositorio.
- Uso de credenciales de AWS mediante variables de entorno.
- Protección de archivos de autenticación de Google Earth Engine.
- Separación del frontend y backend.
- Validación geográfica de los puntos seleccionados para las predicciones.

## 7. Despliegue

El sistema se encuentra desplegado en una instancia Ubuntu de Amazon EC2.

Los servicios principales son:

- `agrointel-api`: backend FastAPI.
- `agrointel-frontend`: interfaz Streamlit.
- PostgreSQL: servicio de base de datos.

El acceso a la aplicación web se realiza mediante la dirección pública de la instancia.

## 8. Consideraciones

La disponibilidad de las funciones geoespaciales depende de la conexión y autenticación con Google Earth Engine.

Asimismo, el acceso a los recursos de AWS depende de la vigencia de las credenciales y permisos configurados.

La arquitectura permite ampliar posteriormente las capacidades del sistema mediante nuevos modelos, variables espectrales y herramientas de análisis territorial.