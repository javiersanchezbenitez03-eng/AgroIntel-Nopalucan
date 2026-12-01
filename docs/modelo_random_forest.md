# Modelo de clasificación Random Forest – AgroIntel-Nopalucan

## 1. Descripción

AgroIntel-Nopalucan utiliza un modelo de aprendizaje automático supervisado basado en Random Forest para clasificar coberturas del suelo del municipio de Nopalucan de la Granja, Puebla.

El modelo analiza características espectrales obtenidas mediante imágenes satelitales Sentinel-2 y calcula índices espectrales que permiten caracterizar las superficies terrestres.

## 2. Variables de entrada

El modelo utiliza nueve variables:

**Bandas espectrales:**
- B2: Azul.
- B3: Verde.
- B4: Rojo.
- B8: Infrarrojo cercano.
- B11: Infrarrojo de onda corta.
- B12: Infrarrojo de onda corta.

**Índices espectrales:**
- NDVI: índice de vegetación.
- NDMI: índice de humedad.
- NDWI: índice de agua.

NDBI también se calcula durante el procesamiento, aunque no forma parte de las nueve variables utilizadas por el modelo principal.

## 3. Clases de cobertura

El modelo clasifica las superficies en cinco categorías:

1. Agua.
2. Vegetación natural.
3. Agricultura.
4. Zona urbana.
5. Suelo desnudo.

## 4. Modelo seleccionado

Se seleccionó Random Forest V1 como modelo principal porque obtuvo resultados ligeramente superiores a la segunda versión en las métricas generales de evaluación.

Características:
- Número de árboles: 300.
- Semilla aleatoria: 42.
- Evaluación mediante separación espacial por bloques.
- Tamaño del bloque: 0.02 grados.
- Muestras de prueba: 2,217.

## 5. Resultados de evaluación

| Métrica | Resultado |
|---|---:|
| Accuracy | 77.31 % |
| Balanced Accuracy | 60.05 % |
| F1 Macro | 59.48 % |
| F1 Weighted | 77.28 % |

## 6. Limitaciones

Durante la evaluación, la clase Agua obtuvo un recall de 0 %. Esto indica que el modelo no identificó correctamente las siete muestras de agua presentes en el conjunto de prueba.

Por ello, los resultados deben interpretarse considerando las diferencias de representación y rendimiento entre las clases.

## 7. Predicción geográfica

La plataforma permite seleccionar un punto dentro del municipio y obtener información espectral de la ubicación seleccionada.

El sistema extrae las características mediante Google Earth Engine y utiliza el modelo Random Forest para estimar la cobertura correspondiente.

La predicción incluye la clase identificada y sus probabilidades estimadas.

## 8. Mejoras futuras

- Incrementar las muestras representativas de agua.
- Mejorar el equilibrio entre las clases.
- Incorporar nuevas muestras de campo.
- Evaluar nuevas versiones del modelo mediante validación espacial.
- Comparar las predicciones con observaciones reales del territorio.