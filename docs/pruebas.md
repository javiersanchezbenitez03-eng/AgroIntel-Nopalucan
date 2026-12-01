# Pruebas finales de funcionamiento – AgroIntel-Nopalucan

## 1. Objetivo

El objetivo de las pruebas finales es verificar el correcto funcionamiento de AgroIntel-Nopalucan, comprobando sus funcionalidades principales, la comunicación entre sus componentes y la disponibilidad de los servicios desplegados en AWS EC2.

Las pruebas permiten comprobar que el sistema puede realizar clasificaciones de uso de suelo, generar predicciones geográficas, almacenar resultados y recuperar información.

## 2. Entorno de pruebas

Las pruebas se realizaron utilizando la infraestructura desplegada en AWS EC2.

**Componentes evaluados:**

- Frontend: Streamlit.
- Backend: FastAPI.
- Base de datos: PostgreSQL.
- Modelo de aprendizaje automático: Random Forest V1.
- Fuente de información satelital: Google Earth Engine.
- Imágenes satelitales: Sentinel-2.
- Almacenamiento de archivos: Amazon S3.
- Sistema operativo del servidor: Ubuntu.

## 3. Resultados de las pruebas

Se realizaron siete pruebas principales para verificar el funcionamiento integral de la plataforma.

### Prueba 1. Predicción geográfica por periodo

**Objetivo:** Comprobar que el sistema puede realizar predicciones geográficas utilizando los tres periodos disponibles.

**Procedimiento:**
1. Ingresar al apartado de predicción geográfica.
2. Seleccionar el año 2024.
3. Elegir un punto dentro del municipio.
4. Ejecutar la clasificación.
5. Repetir el procedimiento para 2025 y 2026.

**Resultado esperado:** El sistema genera una predicción para cada periodo seleccionado.

**Resultado obtenido:** Se realizaron correctamente las predicciones correspondientes a 2024, 2025 y 2026.

**Estado:** APROBADA.

### Prueba 2. Clasificación de diferentes coberturas terrestres

**Objetivo:** Comprobar el comportamiento del modelo al seleccionar diferentes tipos de terrenos.

**Procedimiento:**
1. Seleccionar ubicaciones correspondientes a terrenos agrícolas.
2. Seleccionar ubicaciones de zonas urbanas.
3. Seleccionar ubicaciones de vegetación.
4. Ejecutar las predicciones.
5. Consultar las categorías y probabilidades obtenidas.

**Resultado esperado:** El sistema procesa las ubicaciones seleccionadas y presenta las categorías estimadas por Random Forest.

**Resultado obtenido:** Se realizaron pruebas con terrenos agrícolas, zonas urbanas y áreas de vegetación.

**Estado:** APROBADA.

### Prueba 3. Validación del límite municipal

**Objetivo:** Verificar que el sistema no permita realizar predicciones geográficas fuera del municipio de Nopalucan de la Granja, Puebla.

**Procedimiento:**
1. Ingresar al mapa de predicción geográfica.
2. Seleccionar un punto fuera del límite municipal.
3. Comprobar la respuesta del sistema.

**Resultado esperado:** El sistema rechaza la ubicación externa y evita ejecutar la predicción.

**Resultado obtenido:** Se comprobó que los puntos ubicados fuera del municipio son rechazados.

**Estado:** APROBADA.

### Prueba 4. Predicción manual

**Objetivo:** Comprobar el funcionamiento de la clasificación mediante el ingreso manual de características espectrales.

**Procedimiento:**
1. Ingresar al apartado de predicción manual.
2. Introducir los valores requeridos.
3. Ejecutar la clasificación.
4. Consultar el resultado generado.

**Resultado esperado:** El modelo procesa las características ingresadas y devuelve una categoría estimada.

**Resultado obtenido:** La predicción manual se ejecutó correctamente.

**Estado:** APROBADA.

### Prueba 5. Historial de predicciones

**Objetivo:** Verificar que las predicciones realizadas queden registradas en la base de datos.

**Procedimiento:**
1. Realizar una predicción.
2. Ingresar al apartado de historial.
3. Consultar los registros almacenados.
4. Verificar la información de las predicciones.

**Resultado esperado:** Las predicciones aparecen en el historial y pueden consultarse posteriormente.

**Resultado obtenido:** Se verificó que las predicciones realizadas aparecen en el historial del sistema.

**Estado:** APROBADA.

### Prueba 6. Descarga de archivos CSV y GeoTIFF

**Objetivo:** Comprobar que el sistema permita descargar los resultados generados.

**Procedimiento:**
1. Ingresar al apartado correspondiente a los resultados.
2. Descargar los archivos CSV disponibles.
3. Descargar los mapas de clasificación en formato GeoTIFF.
4. Comprobar que los archivos se descarguen correctamente.

**Resultado esperado:** Los archivos se generan y descargan en los formatos correspondientes.

**Resultado obtenido:** Se verificó la descarga de archivos CSV y mapas GeoTIFF.

**Estado:** APROBADA.

### Prueba 7. Reinicio de EC2 y recuperación de servicios

**Objetivo:** Comprobar que los servicios del sistema puedan iniciar automáticamente después de detener y volver a iniciar la instancia EC2.

**Procedimiento:**
1. Detener la instancia EC2.
2. Esperar a que finalice el proceso de detención.
3. Iniciar nuevamente la instancia.
4. Conectarse al servidor mediante SSH.
5. Consultar el estado de los servicios.
6. Verificar el funcionamiento del frontend y backend.
7. Comprobar la conexión con Google Earth Engine.
8. Realizar una nueva prueba de predicción geográfica.

**Resultado esperado:** Los servicios se inician automáticamente y el sistema recupera su funcionamiento sin necesidad de iniciar manualmente cada componente.

**Resultado obtenido:** Se comprobó el arranque automático de los servicios y la recuperación de la conexión con Google Earth Engine.

**Estado:** APROBADA.

## 4. Resumen general de resultados

| No. | Prueba | Resultado |
|---|---|---|
| 1 | Predicciones 2024, 2025 y 2026 | Aprobada |
| 2 | Clasificación de coberturas | Aprobada |
| 3 | Validación del límite municipal | Aprobada |
| 4 | Predicción manual | Aprobada |
| 5 | Historial de predicciones | Aprobada |
| 6 | Descarga CSV y GeoTIFF | Aprobada |
| 7 | Reinicio de EC2 y conexión GEE | Aprobada |

**Total de pruebas realizadas:** 7.

**Pruebas aprobadas:** 7.

**Pruebas no aprobadas:** 0.

**Porcentaje de pruebas aprobadas:** 100 %.

## 5. Conclusión

Las pruebas finales permitieron comprobar el funcionamiento de las principales funcionalidades de AgroIntel-Nopalucan.

Se verificó la generación de predicciones geográficas para los periodos 2024, 2025 y 2026, la clasificación de diferentes coberturas terrestres, la validación de coordenadas, el almacenamiento de predicciones y la descarga de resultados.

También se comprobó la recuperación de los servicios después del reinicio de la instancia AWS EC2 y la conexión con Google Earth Engine.

Con base en las siete pruebas realizadas, se considera que la versión implementada cumple con las funcionalidades establecidas para el proyecto.