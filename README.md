# 🌱 AgroIntel-Nopalucan

### Sistema inteligente de clasificación de uso de suelo y monitoreo de parcelas agrícolas mediante Sentinel-2 y Random Forest

[![Python](https://img.shields.io/badge/Python-3.13-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B)](https://streamlit.io/)
[![AWS](https://img.shields.io/badge/Cloud-AWS-orange)](https://aws.amazon.com/)

## 📌 Descripción

AgroIntel-Nopalucan es una plataforma web que utiliza imágenes satelitales Sentinel-2 y técnicas de aprendizaje automático para clasificar diferentes coberturas del suelo en el municipio de Nopalucan de la Granja, Puebla.

El proyecto integra procesamiento geoespacial mediante Google Earth Engine, un modelo de clasificación supervisada Random Forest y una plataforma web desplegada en Amazon Web Services (AWS).

Su finalidad es facilitar la consulta, visualización y análisis de información territorial mediante herramientas de inteligencia artificial.

## 🎯 Objetivo general

Desarrollar un sistema inteligente que permita analizar y clasificar las coberturas del suelo mediante imágenes satelitales y aprendizaje automático, proporcionando herramientas de visualización y predicción geográfica para el municipio de Nopalucan de la Granja, Puebla.

## 🛰️ Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python | Procesamiento y desarrollo |
| Google Earth Engine | Obtención y procesamiento satelital |
| Sentinel-2 | Información espectral |
| Scikit-learn | Aprendizaje automático |
| Random Forest | Clasificación supervisada |
| FastAPI | Backend y servicios REST |
| Streamlit | Interfaz web |
| PostgreSQL | Base de datos |
| Amazon S3 | Almacenamiento de archivos |
| Amazon EC2 | Despliegue en la nube |
| Ubuntu | Sistema operativo del servidor |

## 🌍 Coberturas clasificadas

El modelo identifica cinco categorías:

1. Agua.
2. Vegetación natural.
3. Agricultura.
4. Zona urbana.
5. Suelo desnudo.

## 📊 Variables espectrales

El modelo principal utiliza nueve variables de entrada:

**Bandas Sentinel-2:**
- B2
- B3
- B4
- B8
- B11
- B12

**Índices espectrales:**
- NDVI
- NDMI
- NDWI

También se calcula NDBI para análisis complementarios.

## 🤖 Modelo de Machine Learning

Se implementó un algoritmo Random Forest supervisado con las siguientes características:

- 300 árboles de decisión.
- Semilla aleatoria: 42.
- Evaluación mediante separación espacial por bloques.
- Cinco categorías de clasificación.

### Resultados de evaluación – Random Forest V1

| Métrica | Resultado |
|---|---:|
| Accuracy | 77.31 % |
| Balanced Accuracy | 60.05 % |
| F1 Macro | 59.48 % |
| F1 Weighted | 77.28 % |

La evaluación identificó oportunidades de mejora, especialmente en la clasificación de la categoría Agua.

## 🗺️ Funcionalidades principales

- Consulta de información satelital de 2024, 2025 y 2026.
- Visualización de índices espectrales.
- Consulta de estadísticas territoriales.
- Mapas de clasificación de coberturas.
- Comparación de resultados entre periodos.
- Predicción manual mediante variables espectrales.
- Predicción geográfica mediante selección de puntos.
- Validación de coordenadas dentro del municipio.
- Historial de predicciones.
- Descarga de resultados CSV y GeoTIFF.

## 🏗️ Arquitectura del sistema

El proyecto utiliza una arquitectura que separa el frontend y el backend.

- **Frontend:** Streamlit.
- **Backend:** FastAPI.
- **Base de datos:** PostgreSQL.
- **Procesamiento geoespacial:** Google Earth Engine.
- **Almacenamiento:** Amazon S3.
- **Infraestructura:** Amazon EC2 con Ubuntu.

## 📁 Estructura del proyecto

```text
AgroIntel-Nopalucan/
│
├── api/                  # Backend y servicios REST
├── backend/              # Componentes de backend
├── datos/                # Datos del proyecto
├── docs/                 # Documentación técnica
├── frontend/             # Interfaz Streamlit
├── infraestructura/      # Configuración de infraestructura
├── modelos/              # Modelos entrenados
├── pipelines/            # Procesamiento y ML
├── resultados/           # Métricas y resultados
│
├── .env.example          # Plantilla de configuración
├── .gitignore
├── README.md
├── requirements.txt
└── requirements-lock.txt
```

## ⚙️ Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/javiersanchezbenitez03-eng/AgroIntel-Nopalucan.git
```

### 2. Ingresar al proyecto

```bash
cd AgroIntel-Nopalucan
```

### 3. Crear entorno virtual

```bash
python -m venv .venv
```

### 4. Activar entorno virtual

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Linux:

```bash
source .venv/bin/activate
```

### 5. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 6. Configurar variables de entorno

Crear el archivo `.env` utilizando la plantilla:

```powershell
Copy-Item .env.example .env
```

Configurar las credenciales y parámetros necesarios para AWS, Google Earth Engine y PostgreSQL.

### 7. Ejecutar el backend

```bash
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Documentación Swagger:

http://127.0.0.1:8000/docs

### 8. Ejecutar el frontend

En otra terminal:

```bash
python -m streamlit run frontend/app.py
```

Acceso local:

http://localhost:8501

**Nota:** La ejecución completa requiere configurar los servicios externos, las credenciales, la base de datos y el modelo entrenado.

## ☁️ Despliegue en AWS

El sistema se encuentra desplegado en una instancia Amazon EC2 con Ubuntu.

Los servicios principales son:

- `agrointel-api`: backend FastAPI.
- `agrointel-frontend`: interfaz Streamlit.
- PostgreSQL: almacenamiento de registros.

Los servicios utilizan systemd para permitir su administración y arranque automático.

## 📚 Documentación

La documentación complementaria se encuentra en la carpeta `docs/`:

| Documento | Descripción |
|---|---|
| modelo_random_forest.md | Descripción y evaluación del modelo |
| arquitectura.md | Arquitectura tecnológica |
| manual_tecnico.md | Instalación y configuración |
| manual_usuario.md | Uso de la plataforma |
| pruebas.md | Pruebas finales |
| reporte_ejecutivo.md | Resumen general del proyecto |

## ⚠️ Limitaciones

- Las predicciones geográficas están restringidas al municipio de Nopalucan de la Granja.
- Los resultados dependen de la disponibilidad de imágenes satelitales.
- La clasificación es una estimación del modelo y no sustituye verificaciones de campo.
- La clase Agua requiere más muestras representativas para mejorar su desempeño.
- La disponibilidad de las funciones geoespaciales depende de Google Earth Engine.

## 🚀 Mejoras futuras

- Ampliar las muestras de entrenamiento.
- Mejorar la clasificación de cuerpos de agua.
- Incorporar observaciones de campo.
- Evaluar nuevas versiones de Random Forest.
- Ampliar las herramientas de análisis territorial.

## 👨‍💻 Autor

**Javier Sánchez Benítez**

Proyecto académico: AgroIntel-Nopalucan.

## 📄 Licencia

Proyecto desarrollado con fines académicos y de investigación.