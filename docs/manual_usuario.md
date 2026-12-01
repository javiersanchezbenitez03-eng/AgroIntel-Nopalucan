# Manual de usuario – AgroIntel-Nopalucan

## 1. Introducción

AgroIntel-Nopalucan es una plataforma web que permite analizar y visualizar información sobre el uso del suelo del municipio de Nopalucan de la Granja, Puebla.

El sistema utiliza imágenes satelitales Sentinel-2 y técnicas de aprendizaje automático mediante Random Forest para identificar diferentes tipos de cobertura terrestre.

Este manual explica las principales funciones de la plataforma y los pasos para utilizarlas.

## 2. Acceso a la plataforma

Para ingresar al sistema, es necesario acceder mediante la dirección pública configurada para la aplicación desplegada en AWS EC2.

Una vez cargada la página principal, el usuario podrá consultar los diferentes apartados de análisis y visualización.

## 3. Panel principal

El panel principal presenta información general del proyecto y del funcionamiento del sistema.

Entre los datos disponibles se encuentran:

- Periodos satelitales analizados.
- Registros satelitales disponibles.
- Modelo de clasificación activo.
- Accesos a las herramientas de análisis.

## 4. Consulta de información satelital

La plataforma permite consultar información correspondiente a los años 2024, 2025 y 2026.

El usuario puede seleccionar un periodo para visualizar los resultados asociados a las imágenes satelitales procesadas.

La información permite analizar las características espectrales y los cambios en las coberturas terrestres.

## 5. Visualización de índices espectrales

El sistema utiliza índices espectrales para analizar las características de la superficie terrestre.

Los principales índices son:

- NDVI: permite analizar la vegetación.
- NDMI: permite estudiar la humedad de la vegetación y las superficies.
- NDWI: permite identificar características relacionadas con el agua.
- NDBI: permite analizar características asociadas con superficies construidas.

Estos indicadores ayudan a interpretar las condiciones del territorio.

## 6. Clasificación del uso del suelo

La plataforma presenta resultados generados mediante el modelo Random Forest.

Las categorías identificadas son:

1. Agua.
2. Vegetación natural.
3. Agricultura.
4. Zona urbana.
5. Suelo desnudo.

Los resultados pueden consultarse mediante representaciones gráficas y mapas temáticos.

## 7. Predicción geográfica

Esta funcionalidad permite estimar la cobertura terrestre de una ubicación seleccionada dentro del municipio de Nopalucan de la Granja.

### 7.1. Seleccionar el periodo

El usuario debe elegir el año de análisis disponible:

- 2024.
- 2025.
- 2026.

### 7.2. Seleccionar una ubicación

En el mapa interactivo se debe seleccionar un punto dentro del contorno municipal de Nopalucan.

El sistema valida que las coordenadas seleccionadas pertenezcan al área autorizada.

Los puntos ubicados fuera del municipio son rechazados.

### 7.3. Ejecutar la predicción

Después de seleccionar una ubicación válida, se habilita la opción para clasificar el terreno seleccionado.

El sistema consulta la información espectral de la ubicación mediante Google Earth Engine y utiliza el modelo Random Forest para generar la predicción.

### 7.4. Consultar los resultados

El resultado presenta información como:

- Clase de cobertura predicha.
- Código de clase.
- Periodo analizado.
- Coordenadas geográficas.
- Probabilidades estimadas para cada categoría.
- Identificador de la predicción.
- Versión del modelo utilizado.

Las probabilidades representan las estimaciones del clasificador y no deben interpretarse como una certeza absoluta sobre la cobertura terrestre.

## 8. Predicción manual

El sistema también permite realizar predicciones mediante el ingreso de características espectrales, según los campos disponibles en el formulario correspondiente.

Esta modalidad permite evaluar una muestra específica sin seleccionar directamente una ubicación en el mapa.

Los resultados muestran la categoría estimada por el modelo y sus probabilidades.

## 9. Historial de predicciones

Las predicciones realizadas pueden consultarse mediante el apartado de historial.

Esta funcionalidad permite revisar los registros generados y conservar evidencia de las consultas realizadas.

La información almacenada facilita el seguimiento de las predicciones.

## 10. Descarga de resultados

La plataforma permite descargar archivos generados por el sistema.

Entre los formatos disponibles se encuentran:

- CSV: información tabular y resultados de análisis.
- GeoTIFF: mapas geoespaciales de clasificación.

Los archivos pueden utilizarse posteriormente para realizar análisis adicionales mediante herramientas compatibles con información geográfica.

## 11. Restricciones de uso

Para utilizar correctamente el sistema se deben considerar las siguientes restricciones:

- Las predicciones geográficas están limitadas al municipio de Nopalucan de la Granja, Puebla.
- Los puntos externos al límite municipal no son aceptados.
- La disponibilidad de información depende de las imágenes satelitales procesadas.
- Las predicciones dependen de la disponibilidad de Google Earth Engine.
- Los resultados son estimaciones generadas por un modelo de aprendizaje automático.

## 12. Recomendaciones

- Seleccionar cuidadosamente el periodo de análisis.
- Verificar que el punto elegido se encuentre dentro del municipio.
- Consultar las probabilidades junto con la clase predicha.
- Interpretar los resultados considerando las limitaciones del modelo.
- Utilizar los archivos descargados para análisis complementarios.

## 13. Conclusión

AgroIntel-Nopalucan proporciona herramientas para consultar, visualizar y analizar información sobre el uso del suelo mediante imágenes satelitales y aprendizaje automático.

La plataforma facilita la exploración territorial y la generación de predicciones geográficas dentro del municipio de Nopalucan de la Granja, Puebla.