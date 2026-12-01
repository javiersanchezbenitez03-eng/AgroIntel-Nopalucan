
import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import (
    GroupShuffleSplit,
    GroupKFold,
    RandomizedSearchCV
)

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)


# ==================================================
# 1. CONFIGURACION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CARPETA_RESULTADOS = BASE_DIR / "resultados"
CARPETA_MODELOS = BASE_DIR / "modelos"

CARPETA_RESULTADOS.mkdir(parents=True, exist_ok=True)
CARPETA_MODELOS.mkdir(parents=True, exist_ok=True)

ARCHIVO_DATASET = (
    CARPETA_RESULTADOS / "dataset_agrointel.csv"
)

ARCHIVO_MODELO = (
    CARPETA_MODELOS / "random_forest_v2.pkl"
)

ARCHIVO_METRICAS = (
    CARPETA_RESULTADOS / "metricas_random_forest_v2.json"
)

ARCHIVO_MATRIZ = (
    CARPETA_RESULTADOS / "matriz_confusion_v2.csv"
)

ARCHIVO_IMPORTANCIA = (
    CARPETA_RESULTADOS / "importancia_variables_v2.csv"
)

ARCHIVO_PREDICCIONES = (
    CARPETA_RESULTADOS / "predicciones_v2.csv"
)

VARIABLES = [
    "B2", "B3", "B4",
    "B8", "B11", "B12",
    "NDVI", "NDMI", "NDWI"
]

CLASES = [0, 1, 2, 3, 4]

NOMBRES = [
    "Agua",
    "Vegetacion natural",
    "Agricultura",
    "Zona urbana",
    "Suelo desnudo"
]

SEMILLA = 42
TAMANO_BLOQUE = 0.02


# ==================================================
# 2. CARGAR DATASET
# ==================================================

def cargar_dataset():

    print("\nCargando dataset...")

    if not ARCHIVO_DATASET.exists():
        raise FileNotFoundError(
            f"No existe: {ARCHIVO_DATASET}"
        )

    df = pd.read_csv(ARCHIVO_DATASET)

    columnas = VARIABLES + [
        "clase",
        "longitud",
        "latitud"
    ]

    if df[columnas].isnull().any().any():
        raise ValueError("Existen valores nulos.")

    if not np.isfinite(
        df[columnas].to_numpy(dtype=float)
    ).all():
        raise ValueError("Existen valores infinitos.")

    df["clase"] = df["clase"].astype(int)

    if set(df["clase"].unique()) != set(CLASES):
        raise ValueError("No están presentes las cinco clases.")

    print(f"Registros: {len(df)}")
    print(f"Variables: {len(VARIABLES)}")

    return df


# ==================================================
# 3. CREAR GRUPOS ESPACIALES
# ==================================================

def crear_grupos(df):

    bloque_x = np.floor(
        (df["longitud"] - df["longitud"].min())
        / TAMANO_BLOQUE
    ).astype(int)

    bloque_y = np.floor(
        (df["latitud"] - df["latitud"].min())
        / TAMANO_BLOQUE
    ).astype(int)

    grupos = (
        bloque_x.astype(str)
        + "_"
        + bloque_y.astype(str)
    )

    return grupos


# ==================================================
# 4. SEPARAR ENTRENAMIENTO Y PRUEBA
# ==================================================

def separar_datos(df, grupos):

    print("\nSeparacion espacial...")

    X = df[VARIABLES]
    y = df["clase"]

    separacion = None

    # Reproducir la misma separación de V1.
    for semilla in range(SEMILLA, SEMILLA + 200):

        divisor = GroupShuffleSplit(
            n_splits=1,
            test_size=0.20,
            random_state=semilla
        )

        train_idx, test_idx = next(
            divisor.split(X, y, groups=grupos)
        )

        if (
            set(y.iloc[train_idx].unique()) == set(CLASES)
            and set(y.iloc[test_idx].unique()) == set(CLASES)
        ):

            separacion = (
                train_idx,
                test_idx,
                semilla
            )

            break

    if separacion is None:
        raise RuntimeError(
            "No se encontró una separación espacial válida."
        )

    train_idx, test_idx, semilla = separacion

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    y_train = y.iloc[train_idx]
    y_test = y.iloc[test_idx]

    grupos_train = grupos.iloc[train_idx]

    print(f"Semilla: {semilla}")
    print(f"Entrenamiento: {len(X_train)}")
    print(f"Prueba: {len(X_test)}")
    print(f"Bloques de entrenamiento: {grupos_train.nunique()}")

    return (
        X_train,
        X_test,
        y_train,
        y_test,
        grupos_train,
        test_idx
    )


# ==================================================
# 5. OPTIMIZAR HIPERPARAMETROS
# ==================================================

def optimizar_modelo(
    X_train,
    y_train,
    grupos_train
):

    print("\nOPTIMIZANDO RANDOM FOREST V2")

    modelo_base = RandomForestClassifier(
        random_state=SEMILLA,
        n_jobs=1
    )

    parametros = {

        "n_estimators": [300, 500],

        "max_depth": [None, 20],

        "min_samples_split": [2, 5],

        "min_samples_leaf": [1, 2, 4],

        "max_features": ["sqrt", 0.8],

        "class_weight": [
            "balanced",
            "balanced_subsample"
        ]

    }

    validacion = GroupKFold(
        n_splits=3
    )

    busqueda = RandomizedSearchCV(

        estimator=modelo_base,

        param_distributions=parametros,

        n_iter=12,

        scoring="f1_macro",

        cv=validacion,

        random_state=SEMILLA,

        n_jobs=-1,

        verbose=2,

        refit=True,

        error_score="raise"

    )

    busqueda.fit(
        X_train,
        y_train,
        groups=grupos_train
    )

    print("\nMEJORES PARAMETROS")

    print(busqueda.best_params_)

    print(
        f"\nMejor F1 Macro en validación: "
        f"{busqueda.best_score_:.4f}"
    )

    return busqueda.best_estimator_, busqueda


# ==================================================
# 6. EVALUAR MODELO
# ==================================================

def evaluar_modelo(
    modelo,
    X_test,
    y_test
):

    print("\nEVALUACION FINAL V2")

    predicciones = modelo.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predicciones
    )

    balanced = balanced_accuracy_score(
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
        labels=CLASES
    )

    reporte = classification_report(
        y_test,
        predicciones,
        labels=CLASES,
        target_names=NOMBRES,
        output_dict=True,
        zero_division=0
    )

    print(f"\nAccuracy: {accuracy:.4f}")
    print(f"Balanced Accuracy: {balanced:.4f}")
    print(f"F1 Macro: {f1_macro:.4f}")
    print(f"F1 Weighted: {f1_weighted:.4f}")

    print("\nREPORTE DE CLASIFICACION")

    print(
        classification_report(
            y_test,
            predicciones,
            labels=CLASES,
            target_names=NOMBRES,
            zero_division=0
        )
    )

    print("\nMATRIZ DE CONFUSION")

    print(matriz)

    metricas = {
        "version": "Random Forest V2",
        "accuracy": float(accuracy),
        "balanced_accuracy": float(balanced),
        "f1_macro": float(f1_macro),
        "f1_weighted": float(f1_weighted),
        "classification_report": reporte,
        "matriz_confusion": matriz.tolist(),
        "variables": VARIABLES,
        "numero_muestras_prueba": int(len(y_test)),
        "tipo_evaluacion": "espacial",
        "semilla": SEMILLA
    }

    return metricas, matriz, predicciones


# ==================================================
# 7. IMPORTANCIA DE VARIABLES
# ==================================================

def obtener_importancia(modelo):

    importancia = pd.DataFrame({

        "variable": VARIABLES,

        "importancia": modelo.feature_importances_

    })

    importancia = importancia.sort_values(
        "importancia",
        ascending=False
    )

    print("\nIMPORTANCIA DE VARIABLES")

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
    busqueda,
    metricas,
    matriz,
    df,
    test_idx,
    predicciones
):

    print("\nGuardando archivos...")

    joblib.dump(
        modelo,
        ARCHIVO_MODELO
    )

    metricas["mejores_parametros"] = (
        busqueda.best_params_
    )

    metricas["f1_macro_validacion"] = float(
        busqueda.best_score_
    )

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

    matriz_df = pd.DataFrame(
        matriz,
        index=NOMBRES,
        columns=NOMBRES
    )

    matriz_df.to_csv(
        ARCHIVO_MATRIZ,
        encoding="utf-8"
    )

    prueba = df.iloc[test_idx].copy()

    prueba["clase_real"] = prueba["clase"]

    prueba["clase_predicha"] = predicciones

    prueba["nombre_predicho"] = (
        prueba["clase_predicha"]
        .map(dict(enumerate(NOMBRES)))
    )

    prueba.to_csv(
        ARCHIVO_PREDICCIONES,
        index=False,
        encoding="utf-8"
    )

    print("\nARCHIVOS GENERADOS")

    print(ARCHIVO_MODELO)
    print(ARCHIVO_METRICAS)
    print(ARCHIVO_MATRIZ)
    print(ARCHIVO_IMPORTANCIA)
    print(ARCHIVO_PREDICCIONES)


# ==================================================
# 9. PROGRAMA PRINCIPAL
# ==================================================

def main():

    print("=" * 55)
    print("AGROINTEL-NOPALUCAN")
    print("OPTIMIZACION RANDOM FOREST V2")
    print("=" * 55)

    df = cargar_dataset()

    grupos = crear_grupos(df)

    (
        X_train,
        X_test,
        y_train,
        y_test,
        grupos_train,
        test_idx
    ) = separar_datos(df, grupos)

    modelo, busqueda = optimizar_modelo(
        X_train,
        y_train,
        grupos_train
    )

    metricas, matriz, predicciones = evaluar_modelo(
        modelo,
        X_test,
        y_test
    )

    obtener_importancia(modelo)

    guardar_resultados(
        modelo,
        busqueda,
        metricas,
        matriz,
        df,
        test_idx,
        predicciones
    )

    print("\n" + "=" * 55)
    print("RANDOM FOREST V2 FINALIZADO")
    print(f"Accuracy: {metricas['accuracy']:.4f}")
    print(f"F1 Macro: {metricas['f1_macro']:.4f}")
    print("=" * 55)


if __name__ == "__main__":
    main()
