# Reporte ejecutivo – AgroIntel-Nopalucan

## 1. Nombre del proyecto

**AgroIntel-Nopalucan: Sistema inteligente de clasificación de uso de suelo y monitoreo de parcelas agrícolas mediante Sentinel-2 y Random Forest.**

## 2. Resumen ejecutivo

AgroIntel-Nopalucan es un sistema de análisis territorial que utiliza imágenes satelitales y técnicas de aprendizaje automático para identificar diferentes coberturas del suelo en el municipio de Nopalucan de la Granja, Puebla.

La propuesta surge de la importancia de las actividades agrícolas en el municipio y de la necesidad de contar con herramientas que permitan analizar las condiciones del territorio, especialmente en un entorno donde las actividades agrícolas dependen de la disponibilidad de agua.

El sistema integra información satelital Sentinel-2, índices espectrales y un modelo de clasificación Random Forest. Los resultados se presentan mediante una plataforma web desplegada en servicios de Amazon Web Services.

## 3. Problemática identificada

Nopalucan de la Granja, Puebla, cuenta con una importante presencia de terrenos agrícolas y superficies rurales.

La actividad agrícola representa una parte importante del entorno local. Sin embargo, la disponibilidad de agua constituye una condición relevante para el desarrollo de estas actividades.

La falta de herramientas accesibles para consultar y analizar las características de las superficies dificulta la interpretación de los cambios y las condiciones del uso del suelo.

Por ello, se propone utilizar información satelital y técnicas de aprendizaje automático para facilitar el análisis territorial.

## 4. Objetivo general

Desarrollar un sistema inteligente que permita analizar y clasificar las coberturas del suelo del municipio de Nopalucan de la Granja, Puebla, mediante imágenes satelitales Sentinel-2 y el algoritmo Random Forest, integrando herramientas de procesamiento geoespacial y servicios en la nube.

## 5. Objetivos específicos

- Obtener imágenes satelitales Sentinel-2 mediante Google Earth Engine.
- Procesar bandas espectrales e índices relacionados con las características de la superficie.
- Construir un conjunto de datos para entrenar un modelo supervisado.
- Entrenar y evaluar un clasificador Random Forest.
- Identificar cinco categorías de cobertura terrestre.
- Desarrollar una plataforma web para consultar estadísticas, mapas y predicciones.
- Implementar el sistema utilizando servicios de AWS.

## 6. Metodología

El desarrollo se organizó en diferentes etapas.

### 6.1. Obtención de información satelital

Se utilizó la colección COPERNICUS/S2_SR_HARMONIZED de Sentinel-2 mediante Google Earth Engine.

Se trabajó con información correspondiente a los años 2024, 2025 y 2026.

### 6.2. Procesamiento de variables espectrales

Se utilizaron seis bandas espectrales:

B2, B3, B4, B8, B11 y B12.

También se calcularon índices espectrales como NDVI, NDMI, NDWI y NDBI.

### 6.3. Construcción del conjunto de datos

Se generaron muestras con características espectrales y etiquetas de cobertura terrestre.

El conjunto de datos se utilizó para entrenar y evaluar el modelo de aprendizaje automático.

### 6.4. Entrenamiento del modelo

Se implementó Random Forest como algoritmo de clasificación supervisada.

La versión principal utiliza 300 árboles y nueve variables de entrada.

### 6.5. Desarrollo de la plataforma

Se desarrolló una interfaz con Streamlit y un backend con FastAPI.

También se integró PostgreSQL para almacenar registros y Amazon S3 para conservar archivos y resultados.

### 6.6. Despliegue en la nube

La aplicación se desplegó en una instancia Amazon EC2 con Ubuntu.

Se configuraron servicios para administrar el inicio automático del frontend y backend.

## 7. Resultados obtenidos

El sistema permite consultar información satelital y clasificar las superficies en cinco categorías:

1. Agua.
2. Vegetación natural.
3. Agricultura.
4. Zona urbana.
5. Suelo desnudo.

El modelo Random Forest V1 obtuvo los siguientes resultados durante su evaluación espacial:

| Métrica | Resultado |
|---|---:|
| Accuracy | 77.31 % |
| Balanced Accuracy | 60.05 % |
| F1 Macro | 59.48 % |
| F1 Weighted | 77.28 % |

Se realizaron siete pruebas funcionales, todas con resultado satisfactorio.

También se implementó la generación de predicciones geográficas mediante la selección de ubicaciones dentro del municipio.

## 8. Infraestructura tecnológica

El proyecto integra las siguientes tecnologías:

- Python.
- Google Earth Engine.
- Sentinel-2.
- Scikit-learn.
- Random Forest.
- FastAPI.
- Streamlit.
- PostgreSQL.
- Amazon EC2.
- Amazon S3.
- Ubuntu.

## 9. Limitaciones identificadas

Durante la evaluación se identificaron aspectos que requieren atención.

La clase Agua obtuvo un recall de 0 % en el conjunto de prueba, por lo que es necesario ampliar y mejorar las muestras representativas de esta categoría.

Asimismo, las predicciones corresponden a estimaciones generadas a partir de características espectrales y no sustituyen las verificaciones de campo.

El sistema también depende de la disponibilidad de Google Earth Engine y de los servicios configurados en AWS.

## 10. Mejoras futuras

- Incrementar las muestras de entrenamiento de la clase Agua.
- Incorporar observaciones y verificaciones de campo.
- Mejorar el equilibrio entre las categorías.
- Evaluar nuevas versiones del modelo.
- Incorporar nuevos indicadores relacionados con las condiciones agrícolas.
- Ampliar las herramientas de análisis geográfico.

## 11. Conclusión

AgroIntel-Nopalucan demuestra la aplicación de técnicas de aprendizaje automático y procesamiento de imágenes satelitales para analizar el uso del suelo en un entorno territorial real.

El proyecto integra extracción de información geoespacial, procesamiento de variables espectrales, clasificación supervisada y desarrollo de una plataforma web desplegada en la nube.

La solución permite explorar diferentes coberturas terrestres y realizar predicciones geográficas dentro del municipio.

Además, constituye una base tecnológica para futuras mejoras orientadas al análisis agrícola y territorial de Nopalucan de la Granja, Puebla.