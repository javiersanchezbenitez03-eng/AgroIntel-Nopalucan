
import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)


# ==================================================
# 1. CONFIGURACION DEL PROYECTO
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CARPETA_RESULTADOS = BASE_DIR / "resultados"
CARPETA_MODELOS = BASE_DIR / "modelos"

CARPETA_RESULTADOS.mkdir(
    parents=True,
    exist_ok=True
)

CARPETA_MODELOS.mkdir(
    parents=True,
    exist_ok=True
)

ARCHIVO_DATASET = (
    CARPETA_RESULTADOS /
    "dataset_agrointel.csv"
)

ARCHIVO_MODELO = (
    CARPETA_MODELOS /
    "random_forest_agrointel.pkl"
)

ARCHIVO_METRICAS = (
    CARPETA_RESULTADOS /
    "metricas_random_forest.json"
)

ARCHIVO_MATRIZ = (
    CARPETA_RESULTADOS /
    "matriz_confusion.csv"
)

ARCHIVO_IMPORTANCIA = (
    CARPETA_RESULTADOS /
    "importancia_variables.csv"
)

ARCHIVO_PREDICCIONES = (
    CARPETA_RESULTADOS /
    "predicciones_prueba.csv"
)


# ==================================================
# 2. VARIABLES Y CLASES
# ==================================================

VARIABLES = [
    "B2",
    "B3",
    "B4",
    "B8",
    "B11",
    "B12",
    "NDVI",
    "NDMI",
    "NDWI"
]

NOMBRES_CLASES = {
    0: "Agua",
    1: "Vegetacion natural",
    2: "Agricultura",
    3: "Zona urbana",
    4: "Suelo desnudo"
}

ETIQUETAS = [
    0, 1, 2, 3, 4
]

SEMILLA = 42

NUM_ARBOLES = 300

TAMANO_BLOQUE_GRADOS = 0.02


# ==================================================
# 3. CARGAR DATASET
# ==================================================

def cargar_dataset():

    print("\nCargando dataset...")

    if not ARCHIVO_DATASET.exists():

        raise FileNotFoundError(
            f"No existe el dataset: {ARCHIVO_DATASET}"
        )

    df = pd.read_csv(ARCHIVO_DATASET)

    columnas_requeridas = (
        VARIABLES +
        ["clase", "longitud", "latitud"]
    )

    faltantes = [
        columna
        for columna in columnas_requeridas
        if columna not in df.columns
    ]

    if faltantes:

        raise ValueError(
            f"Faltan columnas: {faltantes}"
        )

    if df[columnas_requeridas].isnull().any().any():

        raise ValueError(
            "El dataset contiene valores nulos."
        )

    if not np.isfinite(
        df[columnas_requeridas].to_numpy(dtype=float)
    ).all():

        raise ValueError(
            "El dataset contiene valores infinitos."
        )

    df["clase"] = df["clase"].astype(int)

    if not set(df["clase"].unique()).issubset(ETIQUETAS):

        raise ValueError(
            "Se encontraron etiquetas de clase desconocidas."
        )

    if set(df["clase"].unique()) != set(ETIQUETAS):

        raise ValueError(
            "El dataset no contiene las cinco clases."
        )

    print(f"Registros cargados: {len(df)}")

    print(f"Variables predictoras: {len(VARIABLES)}")

    return df


# ==================================================
# 4. SEPARACION ESPACIAL
# ==================================================

def separar_datos_espaciales(df):

    print("\nSeparando muestras espacialmente...")

    # Crear bloques geograficos de aproximadamente
    # 2 km para evitar mezclar pixeles vecinos
    # entre entrenamiento y prueba.

    grupos_x = np.floor(
        (df["longitud"] - df["longitud"].min())
        / TAMANO_BLOQUE_GRADOS
    ).astype(int)

    grupos_y = np.floor(
        (df["latitud"] - df["latitud"].min())
        / TAMANO_BLOQUE_GRADOS
    ).astype(int)

    grupos = (
        grupos_x.astype(str)
        + "_"
        + grupos_y.astype(str)
    )

    if grupos.nunique() < 2:

        raise ValueError(
            "No existen suficientes bloques espaciales."
        )

    X = df[VARIABLES]

    y = df["clase"]

    # Intentar diferentes semillas para encontrar
    # una separacion que conserve las cinco clases
    # tanto en entrenamiento como en prueba.

    separacion = None

    for semilla in range(SEMILLA, SEMILLA + 200):

        divisor = GroupShuffleSplit(
            n_splits=1,
            test_size=0.20,
            random_state=semilla
        )

        indices_entrenamiento, indices_prueba = next(
            divisor.split(X, y, groups=grupos)
        )

        clases_entrenamiento = set(
            y.iloc[indices_entrenamiento].unique()
        )

        clases_prueba = set(
            y.iloc[indices_prueba].unique()
        )

        if (
            clases_entrenamiento == set(ETIQUETAS)
            and clases_prueba == set(ETIQUETAS)
        ):

            separacion = (
                indices_entrenamiento,
                indices_prueba,
                semilla
            )

            break

    if separacion is None:

        raise RuntimeError(
            "No se encontro una separacion espacial "
            "que incluya las cinco clases en ambos conjuntos. "
            "Se necesita revisar los bloques y las muestras."
        )

    indices_entrenamiento, indices_prueba, semilla_usada = (
        separacion
    )

    X_train = X.iloc[indices_entrenamiento]

    X_test = X.iloc[indices_prueba]

    y_train = y.iloc[indices_entrenamiento]

    y_test = y.iloc[indices_prueba]

    print(f"Semilla de separacion: {semilla_usada}")

    print(
        f"Entrenamiento: {len(X_train)} muestras "
        f"({len(X_train) / len(df) * 100:.2f}%)"
    )

    print(
        f"Prueba: {len(X_test)} muestras "
        f"({len(X_test) / len(df) * 100:.2f}%)"
    )

    print(
        f"Bloques entrenamiento: "
        f"{grupos.iloc[indices_entrenamiento].nunique()}"
    )

    print(
        f"Bloques prueba: "
        f"{grupos.iloc[indices_prueba].nunique()}"
    )

    print("\nClases en entrenamiento:")

    print(y_train.value_counts().sort_index())

    print("\nClases en prueba:")

    print(y_test.value_counts().sort_index())

    return (
        X_train,
        X_test,
        y_train,
        y_test,
        indices_prueba
    )


# ==================================================
# 5. ENTRENAR RANDOM FOREST
# ==================================================

def entrenar_modelo(X_train, y_train):

    print("\nEntrenando Random Forest...")

    modelo = RandomForestClassifier(

        n_estimators=NUM_ARBOLES,

        max_depth=None,

        min_samples_split=2,

        min_samples_leaf=1,

        class_weight="balanced",

        random_state=SEMILLA,

        n_jobs=-1

    )

    modelo.fit(
        X_train,
        y_train
    )

    print("Entrenamiento finalizado.")

    return modelo


# ==================================================
# 6. EVALUAR MODELO
# ==================================================

def evaluar_modelo(
    modelo,
    X_test,
    y_test
):

    print("\nEVALUACION DEL MODELO")

    predicciones = modelo.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predicciones
    )

    balanced_accuracy = balanced_accuracy_score(
        y_test,
        predicciones
    )

    f1_macro = f1_score(
        y_test,
        predicciones,
        average="macro",
        zero_division=0
    )

    f1_weighted = f1_score(
        y_test,
        predicciones,
        average="weighted",
        zero_division=0
    )

    matriz = confusion_matrix(
        y_test,
        predicciones,
        labels=ETIQUETAS
    )

    reporte = classification_report(
        y_test,
        predicciones,
        labels=ETIQUETAS,
        target_names=[
            NOMBRES_CLASES[c]
            for c in ETIQUETAS
        ],
        output_dict=True,
        zero_division=0
    )

    print(
        f"\nAccuracy: {accuracy:.4f}"
    )

    print(
        f"Balanced Accuracy: {balanced_accuracy:.4f}"
    )

    print(
        f"F1 Macro: {f1_macro:.4f}"
    )

    print(
        f"F1 Weighted: {f1_weighted:.4f}"
    )

    print("\nREPORTE DE CLASIFICACION")

    print(
        classification_report(
            y_test,
            predicciones,
            labels=ETIQUETAS,
            target_names=[
                NOMBRES_CLASES[c]
                for c in ETIQUETAS
            ],
            zero_division=0
        )
    )

    print("\nMATRIZ DE CONFUSION")

    print(matriz)

    metricas = {
        "accuracy": float(accuracy),
        "balanced_accuracy": float(balanced_accuracy),
        "f1_macro": float(f1_macro),
        "f1_weighted": float(f1_weighted),
        "classification_report": reporte,
        "matriz_confusion": matriz.tolist(),
        "variables": VARIABLES,
        "numero_arboles": NUM_ARBOLES,
        "semilla": SEMILLA,
        "tipo_evaluacion": "separacion espacial por bloques",
        "tamano_bloque_grados": TAMANO_BLOQUE_GRADOS
    }

    return metricas, matriz, predicciones


# ==================================================
# 7. IMPORTANCIA DE VARIABLES
# ==================================================

def obtener_importancia(modelo):

    print("\nIMPORTANCIA DE VARIABLES")

    importancia = pd.DataFrame({

        "variable": VARIABLES,

        "importancia": modelo.feature_importances_

    })

    importancia = importancia.sort_values(
        by="importancia",
        ascending=False
    )

    print(
        importancia.to_string(index=False)
    )

    importancia.to_csv(
        ARCHIVO_IMPORTANCIA,
        index=False
    )

    return importancia


# ==================================================
# 8. GUARDAR RESULTADOS
# ==================================================

def guardar_resultados(
    modelo,
    metricas,
    matriz,
    importancia,
    df,
    indices_prueba,
    predicciones
):

    print("\nGuardando resultados...")

    # Guardar modelo.
    joblib.dump(
        modelo,
        ARCHIVO_MODELO
    )

    # Guardar metricas.
    with open(
        ARCHIVO_METRICAS,
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            metricas,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    # Guardar matriz de confusion.
    matriz_df = pd.DataFrame(
        matriz,
        index=[
            NOMBRES_CLASES[c]
            for c in ETIQUETAS
        ],
        columns=[
            NOMBRES_CLASES[c]
            for c in ETIQUETAS
        ]
    )

    matriz_df.to_csv(
        ARCHIVO_MATRIZ,
        encoding="utf-8"
    )

    # Guardar predicciones de prueba.
    prueba = df.iloc[indices_prueba].copy()

    prueba["clase_real"] = prueba["clase"]

    prueba["clase_predicha"] = predicciones

    prueba["nombre_predicho"] = (
        prueba["clase_predicha"]
        .map(NOMBRES_CLASES)
    )

    prueba.to_csv(
        ARCHIVO_PREDICCIONES,
        index=False,
        encoding="utf-8"
    )

    print("\nArchivos guardados:")

    print(f"Modelo: {ARCHIVO_MODELO}")

    print(f"Metricas: {ARCHIVO_METRICAS}")

    print(f"Matriz: {ARCHIVO_MATRIZ}")

    print(f"Importancia: {ARCHIVO_IMPORTANCIA}")

    print(f"Predicciones: {ARCHIVO_PREDICCIONES}")


# ==================================================
# 9. EJECUCION PRINCIPAL
# ==================================================

def main():

    print("=" * 55)

    print("AGROINTEL-NOPALUCAN")

    print("ENTRENAMIENTO RANDOM FOREST")

    print("=" * 55)

    df = cargar_dataset()

    (
        X_train,
        X_test,
        y_train,
        y_test,
        indices_prueba
    ) = separar_datos_espaciales(df)

    modelo = entrenar_modelo(
        X_train,
        y_train
    )

    metricas, matriz, predicciones = evaluar_modelo(
        modelo,
        X_test,
        y_test
    )

    importancia = obtener_importancia(
        modelo
    )

    guardar_resultados(
        modelo,
        metricas,
        matriz,
        importancia,
        df,
        indices_prueba,
        predicciones
    )

    print("\n" + "=" * 55)

    print("ENTRENAMIENTO FINALIZADO CORRECTAMENTE")

    print(
        f"Accuracy: {metricas['accuracy']:.4f}"
    )

    print(
        f"F1 Macro: {metricas['f1_macro']:.4f}"
    )

    print("=" * 55)


if __name__ == "__main__":

    main()
