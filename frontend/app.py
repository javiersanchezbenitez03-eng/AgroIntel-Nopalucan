
import requests
import sys
from pathlib import Path
import pandas as pd
import streamlit as st
import numpy as np
import folium
import rasterio
import plotly.graph_objects as go

from rasterio.io import MemoryFile
from rasterio.warp import transform_bounds
from streamlit_folium import st_folium
from PIL import Image
from shapely.geometry import shape, Point

# Permitir importar el paquete pipelines tanto desde la raiz del proyecto
# como al ejecutar Streamlit estando dentro de la carpeta frontend.
PROJECT_ROOT = Path(__file__).resolve().parent
if PROJECT_ROOT.name.lower() == "frontend":
    PROJECT_ROOT = PROJECT_ROOT.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =====================================================
# 1. CONFIGURACION GENERAL
# =====================================================

API_URL = "http://127.0.0.1:8000"

BASE_YEARS = [2024, 2025, 2026]

CLASES = {
    0: "Agua",
    1: "Vegetacion natural",
    2: "Agricultura",
    3: "Zona urbana",
    4: "Suelo desnudo"
}

COLORES_CLASES = {
    0: (30, 136, 229, 255),
    1: (46, 125, 50, 255),
    2: (253, 216, 53, 255),
    3: (229, 57, 53, 255),
    4: (141, 110, 99, 255)
}

COLORES_HEX = {
    0: "#1E88E5",
    1: "#2E7D32",
    2: "#FDD835",
    3: "#E53935",
    4: "#8D6E63"
}


st.set_page_config(
    page_title="AgroIntel-Nopalucan",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. ESTILOS
# =====================================================

st.markdown("""
<style>
:root {
    --navy: #20354A;
    --blue: #3478A8;
    --blue-soft: #EAF2F8;
    --green: #4D8065;
    --paper: #F3F6F9;
    --surface: #FFFFFF;
    --line: #DFE6ED;
    --ink: #263746;
    --muted: #718092;
}

.stApp, [data-testid="stAppViewContainer"] {
    background: var(--paper);
    color: var(--ink);
}
[data-testid="stHeader"] {
    background: rgba(243,246,249,.96);
}
.block-container {
    max-width: 1500px;
    padding: 1.5rem 2.2rem 3rem;
}

/* Sidebar oscura estilo Geospatial Intelligence (diseno 3) */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #172A35 0%, #203D43 58%, #244B43 100%);
    border-right: 1px solid #29434A;
}
[data-testid="stSidebar"] > div:first-child {
    padding: 1.35rem .95rem;
}
[data-testid="stSidebar"] * {
    color: #F1F6F4 !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 9px;
    padding: .48rem .62rem;
    margin: .1rem 0;
    transition: background .15s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(255,255,255,.11);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: rgba(105, 173, 125, .22);
}
[data-testid="stSidebar"] hr {
    border-color: rgba(235,245,239,.22);
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #B8C9C3 !important;
}

/* Encabezado tipo SaaS / BI */
.agro-hero {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-left: 6px solid var(--blue);
    padding: 1.65rem 1.9rem;
    border-radius: 15px;
    margin: .2rem 0 1.65rem;
    box-shadow: 0 5px 18px rgba(32,53,74,.045);
}
.agro-hero .eyebrow {
    color: var(--blue);
    font-size: .75rem;
    font-weight: 800;
    letter-spacing: .12em;
    text-transform: uppercase;
    margin-bottom: .55rem;
}
.agro-hero h1 {
    color: var(--navy) !important;
    font-size: clamp(1.9rem, 3.5vw, 2.65rem);
    line-height: 1.12;
    margin: 0 0 .55rem;
    font-weight: 800;
}
.agro-hero p {
    color: #526477 !important;
    font-size: .98rem;
    margin: .2rem 0;
}
.agro-hero .meta {
    display: inline-block;
    margin-top: .75rem;
    padding: .38rem .72rem;
    background: var(--blue-soft);
    border: 1px solid #D8E5F0;
    border-radius: 8px;
    color: var(--navy);
    font-size: .82rem;
    font-weight: 650;
}

/* Titulos y jerarquia */
h1, h2, h3, h4 {
    color: var(--navy) !important;
    letter-spacing: -.02em;
}
h1, h2 { font-weight: 780 !important; }
h2 {
    padding-bottom: .42rem;
    border-bottom: 1px solid var(--line);
}
h3 { font-weight: 700 !important; }
p, label, li, [data-testid="stMarkdownContainer"] {
    color: var(--ink);
}
[data-testid="stCaptionContainer"], small {
    color: var(--muted) !important;
}

/* KPI: tarjetas blancas, compactas y uniformes */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 1rem 1.05rem;
    box-shadow: 0 3px 12px rgba(32,53,74,.035);
    min-height: 106px;
}
[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-size: .82rem;
    font-weight: 650;
}
[data-testid="stMetricValue"] {
    color: var(--navy) !important;
    font-weight: 760;
}

/* Tablas, formularios y controles */
[data-testid="stDataFrame"], [data-testid="stTable"] {
    background: white;
    border: 1px solid var(--line);
    border-radius: 11px;
    overflow: hidden;
}
[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--line) !important;
    border-radius: 12px;
}
.stSelectbox > div > div, .stNumberInput > div > div,
.stTextInput > div > div, [data-baseweb="select"] > div {
    border-radius: 8px;
    border-color: var(--line);
}

/* Botones: azul corporativo */
.stButton button, .stFormSubmitButton button,
.stDownloadButton button {
    background: var(--blue);
    color: white !important;
    border: 1px solid var(--blue);
    border-radius: 8px;
    min-height: 2.55rem;
    font-weight: 680;
}
.stButton button:hover, .stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    background: #285F88;
    border-color: #285F88;
    box-shadow: 0 4px 12px rgba(52,120,168,.17);
}

/* Alertas y visualizaciones */
[data-testid="stAlert"] {
    border-radius: 10px;
}
[data-testid="stAlert"] p {
    color: inherit !important;
}
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"],
[data-testid="stPyplotGlobalUse"] {
    background: white;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: .45rem;
}
hr { border-color: var(--line); }
a { color: var(--blue) !important; }

@media (max-width: 768px) {
    .block-container { padding: 1rem .85rem 2rem; }
    .agro-hero { padding: 1.25rem; }
    .agro-hero h1 { font-size: 1.8rem; }
    [data-testid="stMetric"] { min-height: auto; }
}

/* Inicio renovado: hero, KPI, acerca del proyecto y leyenda */
.agro-home-hero {
    position: relative;
    overflow: hidden;
    display: grid;
    grid-template-columns: minmax(0, 1.55fr) minmax(220px, .75fr);
    gap: 1.4rem;
    align-items: center;
    padding: 2rem 2.1rem;
    border-radius: 18px;
    color: #FFFFFF;
    background: linear-gradient(118deg, #18364B 0%, #245E78 58%, #3478A8 100%);
    box-shadow: 0 12px 28px rgba(32,53,74,.13);
    margin: .25rem 0 1.7rem;
}
.agro-home-hero:after {
    content: "";
    position: absolute;
    width: 310px;
    height: 310px;
    right: -100px;
    top: -150px;
    border-radius: 50%;
    border: 1px solid rgba(255,255,255,.15);
    box-shadow: 0 0 0 35px rgba(255,255,255,.035),
                0 0 0 75px rgba(255,255,255,.025);
}
.agro-home-hero .hero-eyebrow {
    color: #C5DDEC;
    font-size: .73rem;
    font-weight: 800;
    letter-spacing: .14em;
    text-transform: uppercase;
    margin-bottom: .75rem;
}
.agro-home-hero h1 {
    color: #FFFFFF !important;
    font-size: clamp(2rem, 3.5vw, 2.8rem);
    line-height: 1.08;
    margin: 0 0 .65rem;
    font-weight: 820;
}
.agro-home-hero p {
    color: #EAF2F7 !important;
    margin: .25rem 0;
    font-size: .96rem;
}
.hero-tags {
    display: flex;
    flex-wrap: wrap;
    gap: .55rem;
    margin-top: 1.15rem;
}
.hero-tag {
    display: inline-flex;
    padding: .42rem .72rem;
    border-radius: 8px;
    background: rgba(255,255,255,.12);
    border: 1px solid rgba(255,255,255,.24);
    color: #FFFFFF;
    font-size: .8rem;
    font-weight: 650;
}
.hero-side {
    position: relative;
    z-index: 1;
    justify-self: end;
    text-align: center;
    padding: 1.1rem 1.3rem;
    min-width: 190px;
    border: 1px solid rgba(255,255,255,.2);
    border-radius: 16px;
    background: rgba(255,255,255,.10);
    backdrop-filter: blur(4px);
}
.hero-side .sat-icon { font-size: 3.2rem; line-height: 1.3; }
.hero-side strong { display:block; color:#FFFFFF; font-size:.95rem; }
.hero-side span { color:#D7E7F0; font-size:.77rem; }

.home-section-heading {
    display:flex;
    align-items:center;
    gap:.65rem;
    color:#20354A;
    font-size:1.55rem;
    font-weight:800;
    letter-spacing:-.025em;
    margin: .15rem 0 .95rem;
}
.home-section-heading .heading-mark {
    width:5px; height:25px; border-radius:5px; background:#3478A8;
}
.home-kpi {
    position:relative;
    min-height:142px;
    padding:1.05rem 1.05rem .95rem;
    background:#FFFFFF;
    border:1px solid #DFE6ED;
    border-radius:14px;
    box-shadow:0 4px 14px rgba(32,53,74,.045);
}
.home-kpi:before {
    content:"";
    position:absolute;
    top:0; left:0; right:0;
    height:4px;
    border-radius:14px 14px 0 0;
    background:var(--kpi-accent,#3478A8);
}
.home-kpi-icon {
    width:36px; height:36px;
    display:flex; align-items:center; justify-content:center;
    border-radius:10px;
    background:var(--kpi-tint,#EAF2F8);
    color:var(--kpi-accent,#3478A8);
    font-size:1.15rem;
    margin-bottom:.65rem;
}
.home-kpi-label { color:#718092; font-size:.79rem; font-weight:700; }
.home-kpi-value {
    color:#20354A;
    font-size:1.55rem;
    line-height:1.2;
    font-weight:820;
    margin:.2rem 0;
    overflow-wrap:anywhere;
}
.home-kpi-note { color:#8A97A5; font-size:.74rem; }

.home-about {
    display:grid;
    grid-template-columns:minmax(0,1.4fr) minmax(230px,.8fr);
    gap:1.1rem;
    padding:1.25rem;
    border:1px solid #DFE6ED;
    border-radius:15px;
    background:#FFFFFF;
    box-shadow:0 4px 14px rgba(32,53,74,.035);
    margin:.4rem 0 1.2rem;
}
.home-about h3 { color:#20354A !important; margin:.05rem 0 .55rem; font-size:1.12rem; }
.home-about p { color:#586B7D; font-size:.88rem; line-height:1.65; margin:.3rem 0; }
.about-feature-list { display:grid; grid-template-columns:1fr 1fr; gap:.55rem; align-content:center; }
.about-feature {
    background:#F3F7FA;
    border:1px solid #E4EBF1;
    border-radius:9px;
    padding:.65rem .7rem;
    color:#38536A;
    font-size:.78rem;
    font-weight:700;
}
.coverage-card {
    background:#FFFFFF;
    border:1px solid #DFE6ED;
    border-radius:12px;
    padding:.85rem .65rem;
    text-align:center;
    box-shadow:0 3px 10px rgba(32,53,74,.035);
    min-height:105px;
}
.coverage-swatch {
    width:34px; height:8px; border-radius:20px;
    margin:0 auto .7rem;
}
.coverage-name { color:#30465A; font-size:.78rem; font-weight:750; }
.coverage-code { color:#8A97A5; font-size:.7rem; margin-top:.25rem; }
@media (max-width: 850px) {
    .agro-home-hero { grid-template-columns:1fr; padding:1.45rem; }
    .hero-side { justify-self:start; display:flex; align-items:center; gap:.8rem; text-align:left; min-width:0; }
    .hero-side .sat-icon { font-size:2.2rem; }
    .home-about { grid-template-columns:1fr; }
}
@media (max-width: 600px) {
    .about-feature-list { grid-template-columns:1fr 1fr; }
    .home-kpi { min-height:125px; }
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. FUNCIONES DE CONEXION CON FASTAPI
# =====================================================

def consultar_api(endpoint):

    try:

        respuesta = requests.get(
            f"{API_URL}{endpoint}",
            timeout=60
        )

        respuesta.raise_for_status()

        return respuesta.json()

    except requests.exceptions.RequestException as error:

        st.error(
            f"No se pudo conectar con FastAPI: {error}"
        )

        return None


def enviar_prediccion(datos):

    try:

        respuesta = requests.post(
            f"{API_URL}/predecir",
            json=datos,
            timeout=60
        )

        respuesta.raise_for_status()

        return respuesta.json()

    except requests.exceptions.RequestException as error:

        st.error(
            f"Error al realizar la prediccion: {error}"
        )

        return None


def enviar_prediccion_geografica(latitud, longitud, anio):
    """Solicita a FastAPI una prediccion a partir de un punto Sentinel-2."""
    try:
        respuesta = requests.post(
            f"{API_URL}/predecir/geografica",
            json={
                "latitud": float(latitud),
                "longitud": float(longitud),
                "anio": int(anio)
            },
            timeout=240
        )
        respuesta.raise_for_status()
        return respuesta.json()

    except requests.exceptions.HTTPError as error:
        detalle = ""
        try:
            cuerpo = error.response.json()
            detalle = cuerpo.get("detail", cuerpo)
        except Exception:
            detalle = error.response.text if error.response is not None else str(error)
        st.error(f"La API rechazo la prediccion geografica: {detalle}")
        return None

    except requests.exceptions.RequestException as error:
        st.error(f"No se pudo completar la prediccion geografica: {error}")
        return None


def descargar_geotiff(anio):

    try:

        respuesta = requests.get(
            f"{API_URL}/clasificacion/{anio}",
            timeout=120
        )

        respuesta.raise_for_status()

        return respuesta.content

    except requests.exceptions.RequestException as error:

        st.error(
            f"No se pudo descargar el mapa de {anio}: {error}"
        )

        return None


@st.cache_data(ttl=3600, show_spinner=False)
def obtener_url_sentinel2_nopalucan(anio, geojson_municipal):
    """Crea una capa RGB de Sentinel-2 para el año elegido en Nopalucan."""
    import ee
    from pipelines.extraccion_gee import conectar_gee

    if not conectar_gee():
        raise RuntimeError("No fue posible conectar con Google Earth Engine.")

    region = ee.Geometry(geojson_municipal)
    # Ampliar la imagen 10 km alrededor del municipio para conservar
    # el contexto geografico exterior sin ampliar el area autorizada.
    region_visualizacion = region.buffer(10000)
    coleccion = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(region_visualizacion)
        .filterDate(f"{int(anio)}-01-01", f"{int(anio) + 1}-01-01")
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40))
    )

    cantidad = coleccion.size().getInfo()
    if not cantidad:
        raise RuntimeError(f"No hay imágenes Sentinel-2 disponibles para {anio}.")

    # El mosaico se dibuja tambien fuera de Nopalucan; la validacion
    # de coordenadas sigue usando exclusivamente el poligono municipal.
    composicion = coleccion.median().clip(region_visualizacion)
    visualizacion = {
        "bands": ["B4", "B3", "B2"],
        "min": 0,
        "max": 3000,
        "gamma": 1.15
    }
    mapa_id = composicion.getMapId(visualizacion)
    url = mapa_id.get("tile_fetcher").url_format
    if not url:
        raise RuntimeError("Google Earth Engine no devolvió la URL de los mosaicos.")
    return url, int(cantidad)


@st.cache_data(ttl=86400, show_spinner="Cargando limite municipal de Nopalucan...")
def cargar_limite_nopalucan():
    """Obtiene una vez al dia el poligono oficial usado por el backend."""
    from pipelines.extraccion_gee import (
        conectar_gee,
        obtener_limite_municipal
    )

    if not conectar_gee():
        raise RuntimeError("No fue posible conectar con Google Earth Engine.")

    geometria_ee = obtener_limite_municipal()
    if geometria_ee is None:
        raise RuntimeError("No se encontro el limite de Nopalucan.")

    geojson = geometria_ee.getInfo()
    poligono = shape(geojson)
    if poligono.is_empty or not poligono.is_valid:
        raise RuntimeError("El limite municipal recibido no es valido.")

    # bounds en orden: longitud_min, latitud_min, longitud_max, latitud_max
    return geojson, tuple(float(v) for v in poligono.bounds)


# =====================================================
# 4. PROCESAMIENTO Y VISUALIZACION GEOGRAFICA
# =====================================================

def procesar_raster(contenido):

    with MemoryFile(contenido) as memoria:

        with memoria.open() as raster:

            datos = raster.read(1)

            oeste, sur, este, norte = transform_bounds(
                raster.crs,
                "EPSG:4326",
                *raster.bounds
            )

            imagen = np.zeros(
                (raster.height, raster.width, 4),
                dtype=np.uint8
            )

            for codigo, color in COLORES_CLASES.items():

                mascara = datos == codigo

                imagen[mascara] = color

            centro_lat = (sur + norte) / 2
            centro_lon = (oeste + este) / 2

            return (
                imagen,
                [[sur, oeste], [norte, este]],
                [centro_lat, centro_lon]
            )


def crear_mapa_clasificacion(contenido, anio):

    imagen, limites, centro = procesar_raster(contenido)

    mapa = folium.Map(
        location=centro,
        zoom_start=12,
        tiles="OpenStreetMap",
        control_scale=True
    )

    folium.raster_layers.ImageOverlay(
        image=Image.fromarray(imagen),
        bounds=limites,
        opacity=0.80,
        interactive=True,
        cross_origin=False,
        name=f"Clasificacion {anio}"
    ).add_to(mapa)

    folium.LayerControl().add_to(mapa)

    return mapa


def mostrar_leyenda():

    st.markdown("### Leyenda de cobertura")

    columnas = st.columns(5)

    for columna, (codigo, nombre) in zip(
        columnas,
        CLASES.items()
    ):

        columna.markdown(
            f"""
            <div style="
                background-color:{COLORES_HEX[codigo]};
                padding:12px 5px;
                border-radius:8px;
                text-align:center;
                color:#222;
                font-weight:bold;
                font-size:12px;
                min-height:55px;
            ">
                {nombre}
            </div>
            """,
            unsafe_allow_html=True
        )


def mostrar_mapa(anio, key):

    contenido = descargar_geotiff(anio)

    if contenido is None:
        return

    try:

        mapa = crear_mapa_clasificacion(
            contenido,
            anio
        )

        st_folium(
            mapa,
            width=None,
            height=580,
            use_container_width=True,
            key=key
        )

        st.download_button(
            label=f"Descargar mapa GeoTIFF {anio}",
            data=contenido,
            file_name=f"clasificacion_{anio}.tif",
            mime="image/tiff",
            key=f"descarga_{key}"
        )

    except Exception as error:

        st.error(
            f"Error al visualizar el mapa: {error}"
        )


# =====================================================
# 5. ENCABEZADO
# =====================================================

st.markdown("""
<div class="agro-home-hero">
    <div>
        <div class="hero-eyebrow">Plataforma de inteligencia territorial · Puebla</div>
        <h1>🌱 AgroIntel-Nopalucan</h1>
        <p><strong>Sistema inteligente de clasificación de uso de suelo</strong></p>
        <p>Monitoreo agrícola con imágenes Sentinel-2, índices espectrales y aprendizaje automático.</p>
        <div class="hero-tags">
            <span class="hero-tag">📍 Nopalucan de la Granja, Puebla</span>
            <span class="hero-tag">📅 Periodo 2024–2026</span>
            <span class="hero-tag">🛰️ Sentinel-2</span>
        </div>
    </div>
    <div class="hero-side">
        <div class="sat-icon">🛰️</div>
        <strong>Observación satelital</strong>
        <span>Clasificación y monitoreo territorial</span>
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 6. MENU LATERAL
# =====================================================

st.sidebar.title("🌱 AgroIntel")

pagina = st.sidebar.radio(
    "Navegacion",
    [
        "Inicio",
        "Analisis satelital",
        "Uso de suelo",
        "Comparacion",
        "Prediccion",
        "Historial"
    ]
)

st.sidebar.divider()

st.sidebar.markdown(
    "**Sistema de monitoreo agrícola**"
)

st.sidebar.caption(
    "AgroIntel-Nopalucan | Version 2.0"
)


# =====================================================
# 7. PAGINA PRINCIPAL
# =====================================================

if pagina == "Inicio":

    estado = consultar_api("/health")
    estadisticas = consultar_api("/estadisticas")
    superficies = consultar_api("/superficies")
    metricas = consultar_api("/modelo/metricas")

    if estado and estadisticas and superficies:

        periodos = len(estadisticas["estadisticas"])
        total_registros = superficies["total_registros"]
        sistema_activo = estado["estado"] == "activo"

        st.markdown(
            '<div class="home-section-heading"><span class="heading-mark"></span>Panel general</div>',
            unsafe_allow_html=True
        )

        kpis = [
            ("◉", "Estado del sistema", "Activo" if sistema_activo else "Inactivo",
             "API y servicios principales", "#4D8065", "#EDF5EF"),
            ("▦", "Periodos analizados", str(periodos),
             "Años 2024–2026", "#3478A8", "#EAF2F8"),
            ("⌁", "Registros satelitales", f"{total_registros:,}",
             "Datos disponibles en el sistema", "#8066A5", "#F3EFF9"),
            ("✦", "Modelo activo", "Random Forest V1",
             "Clasificador de uso de suelo", "#B0803F", "#F8F1E7")
        ]

        cols = st.columns(4)
        for col, (icono, etiqueta, valor, nota, acento, tinte) in zip(cols, kpis):
            with col:
                st.markdown(f"""
                <div class="home-kpi" style="--kpi-accent:{acento};--kpi-tint:{tinte}">
                    <div class="home-kpi-icon">{icono}</div>
                    <div class="home-kpi-label">{etiqueta}</div>
                    <div class="home-kpi-value">{valor}</div>
                    <div class="home-kpi-note">{nota}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div style="height:1.1rem"></div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="home-about">
            <div>
                <h3>Acerca del proyecto</h3>
                <p>AgroIntel-Nopalucan es una plataforma para analizar la cobertura y el uso de suelo del municipio de Nopalucan de la Granja, Puebla.</p>
                <p>Integra imágenes satelitales Sentinel-2, índices espectrales y aprendizaje automático mediante Random Forest para generar información territorial de apoyo al monitoreo agrícola.</p>
            </div>
            <div class="about-feature-list">
                <div class="about-feature">🛰️ Imágenes Sentinel-2</div>
                <div class="about-feature">🌿 Índices espectrales</div>
                <div class="about-feature">🧠 Random Forest</div>
                <div class="about-feature">🗺️ Análisis geoespacial</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(
            '<div class="home-section-heading"><span class="heading-mark"></span>Clases de cobertura identificadas</div>',
            unsafe_allow_html=True
        )

        estilos_cobertura = {
            0: ("#E3F2FD", "#1565C0", '<path d="M12 2C9 7 5 11 5 15a7 7 0 0 0 14 0c0-4-4-8-7-13Z"/><path d="M8 15a4 4 0 0 0 4 4"/>'),
            1: ("#E8F5E9", "#2E7D32", '<path d="m8 2-6 9h3l-4 6h14l-4-6h3L8 2Zm0 15v5M17 5l5 8h-3l4 6h-8m3 0v3"/>'),
            2: ("#FFF8D9", "#856400", '<path d="M5 21 19 3M8 17C2 17 2 11 3 9c5 0 7 3 5 8Zm4-5C6 12 7 6 8 4c5 1 6 4 4 8Zm0 0c0-5 5-7 9-6 0 5-4 7-9 6Zm-4 5c3-4 7-4 11-2-2 5-7 5-11 2Z"/>'),
            3: ("#FFEBEE", "#C62828", '<path d="M3 22V8h8v14M11 22V2h10v20M1 22h22M6 11h2m-2 4h2m-2 4h2m6-13h4m-4 4h4m-4 4h4m-4 4h4"/>'),
            4: ("#EFEBE9", "#795548", '<path d="m2 18 7-12 5 8 3-5 5 9H2ZM2 22h20M7 10l2 2 2-2"/>')
        }

        columnas_clases = st.columns(5)
        for columna, (codigo, nombre) in zip(columnas_clases, CLASES.items()):
            fondo, tinta, trazos = estilos_cobertura[codigo]
            nombre_visible = "Vegetación natural" if codigo == 1 else nombre
            with columna:
                st.markdown(f"""
                <div style="background:{fondo};border:1px solid {COLORES_HEX[codigo]};border-radius:14px;padding:18px 8px;text-align:center;min-height:150px;box-sizing:border-box;">
                    <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="{tinta}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{trazos}</svg>
                    <div style="color:{tinta};font-size:0.9rem;font-weight:750;margin-top:10px;">{nombre_visible}</div>
                    <div style="color:{tinta};font-size:0.75rem;margin-top:5px;">Clase {codigo}</div>
                    <div style="background:{COLORES_HEX[codigo]};width:30px;height:4px;border-radius:4px;margin:10px auto 0;"></div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div style="height:.5rem"></div>', unsafe_allow_html=True)

        st.subheader("Estado de los servicios")

        db_activa = bool(estado.get("conexion_base_datos"))

        st.markdown("""
        <style>
        .service-card {
            display: flex;
            align-items: center;
            gap: 14px;
            background: #FFFFFF;
            border: 1px solid #DFE6ED;
            border-radius: 13px;
            padding: 15px 18px;
            min-height: 76px;
            box-shadow: 0 3px 12px rgba(32,53,74,.035);
        }
        .service-orb {
            width: 42px;
            height: 42px;
            min-width: 42px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 19px;
            font-weight: 800;
        }
        .service-orb.ok { background: #4D8065; }
        .service-orb.off { background: #C58A43; }
        .service-name {
            color: #20354A;
            font-weight: 750;
            font-size: .98rem;
            margin-bottom: 3px;
        }
        .service-state {
            color: #718092;
            font-size: .82rem;
        }
        .metric-circle-card {
            background: #FFFFFF;
            border: 1px solid #DFE6ED;
            border-radius: 15px;
            padding: 12px 10px 14px;
            text-align: center;
            box-shadow: 0 3px 12px rgba(32,53,74,.035);
        }
        .metric-circle-title {
            color: #526477;
            font-weight: 700;
            font-size: .9rem;
            margin-top: 2px;
        }
        </style>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns(2)

        with c1:
            st.markdown("""
            <div class="service-card">
                <div class="service-orb ok">✓</div>
                <div>
                    <div class="service-name">FastAPI</div>
                    <div class="service-state">Conectado correctamente</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with c2:
            if db_activa:
                st.markdown("""
                <div class="service-card">
                    <div class="service-orb ok">✓</div>
                    <div>
                        <div class="service-name">PostgreSQL</div>
                        <div class="service-state">Conectado correctamente</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="service-card">
                    <div class="service-orb off">!</div>
                    <div>
                        <div class="service-name">PostgreSQL</div>
                        <div class="service-state">No se pudo verificar la conexión</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        if metricas:

            st.divider()
            st.subheader("Rendimiento del modelo")

            for metrica in metricas["metricas"]:

                if metrica["version"] == "V1":

                    indicadores = [
                        ("Accuracy", metrica["accuracy"], "#28658F", "#E3F0FA", "◎", "Exactitud global"),
                        ("F1 Macro", metrica["f1_macro"], "#2E7D32", "#E8F5E9", "⚖", "Promedio entre clases"),
                        ("F1 Weighted", metrica["f1_weighted"], "#705397", "#F0EAF8", "▥", "Promedio ponderado por soporte")
                    ]

                    columnas = st.columns(3)

                    for columna, (nombre, valor, color, fondo, icono, descripcion) in zip(columnas, indicadores):
                        porcentaje = max(0.0, min(float(valor) * 100, 100.0))

                        with columna:
                            st.markdown(f"""
                            <div style="background:{fondo};border:1px solid {color}25;border-radius:16px;padding:20px;min-height:175px;box-sizing:border-box;">
                                <div style="font-size:30px;color:{color};line-height:1.2;margin-bottom:10px;">{icono}</div>
                                <div style="color:{color};font-size:15px;font-weight:700;">{nombre}</div>
                                <div style="color:{color};font-size:34px;font-weight:800;line-height:1.35;">{porcentaje:.2f}%</div>
                                <div role="progressbar" aria-label="{nombre}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{porcentaje:.2f}" style="background:#FFFFFF;height:8px;border-radius:10px;overflow:hidden;margin:10px 0;">
                                    <div style="background:{color};height:100%;width:{porcentaje:.4f}%;border-radius:10px;"></div>
                                </div>
                                <div style="color:{color};font-size:12px;">{descripcion}</div>
                            </div>
                            """, unsafe_allow_html=True)


# =====================================================
# 8. ANALISIS SATELITAL
# =====================================================

elif pagina == "Analisis satelital":

    st.header("Análisis satelital")
    datos = consultar_api("/estadisticas")

    if datos and datos.get("estadisticas"):
        df = pd.DataFrame(datos["estadisticas"]).sort_values("anio")
        indices = {
            "NDVI": ("Vegetación", "Permite analizar el verdor de la cobertura vegetal.", "🌿", "#2E7D32", "#E8F5E9"),
            "NDMI": ("Humedad", "Relacionado con la humedad de la vegetación.", "💧", "#1565C0", "#E3F2FD"),
            "NDWI": ("Agua", "Ayuda a identificar superficies de agua.", "≈", "#007C91", "#E0F4F6"),
            "NDBI": ("Áreas construidas", "Resalta superficies construidas, aunque puede confundirse con suelo desnudo.", "▥", "#795548", "#EFEBE9")
        }
        st.subheader("Estadísticas por periodo")
        cols = st.columns(min(3, len(df)))
        for i, (_, fila) in enumerate(df.iterrows()):
            filas_html = "".join(f'<div style="display:flex;justify-content:space-between;padding:9px 0;border-top:1px solid #E5EBF0;color:{indices[k][3]};font-weight:650"><span>{k}</span><span>{float(fila[k]):.4f}</span></div>' for k in indices)
            with cols[i % len(cols)]:
                st.markdown(f"""
<div style="background:white;border:1px solid #DFE6ED;border-radius:16px;padding:18px;color:#20354A;margin-bottom:10px">
<div style="background:#E3F0FA;border-radius:10px;padding:12px;font-size:24px;font-weight:800">{int(fila['anio'])}<div style="font-size:12px;font-weight:500">Periodo satelital</div></div>
<div style="font-size:30px;font-weight:800;margin-top:14px">🛰️ {int(fila['imagenes'])}</div>
<div style="font-size:13px;color:#526477;margin-bottom:12px">Imágenes procesadas</div>{filas_html}</div>
""", unsafe_allow_html=True)
        st.caption("2026 corresponde a un periodo de análisis incompleto.")
        st.divider()
        st.subheader("Evolución de índices espectrales")
        indice = st.segmented_control("Selecciona un índice espectral", list(indices), default="NDVI", key="indice_espectral") or "NDVI"
        nombre, descripcion, icono, color, fondo = indices[indice]
        st.caption(f"{indice} · {nombre}")
        fig = go.Figure(go.Scatter(x=df["anio"].astype(str), y=df[indice], mode="lines+markers+text", text=[f"{v:.4f}" for v in df[indice]], textposition="top center", textfont=dict(color=color), line=dict(color=color,width=3), marker=dict(size=9,color=color,line=dict(color="white",width=2)), fill="tozeroy", fillcolor=fondo, hovertemplate="Año %{x}<br>Valor %{y:.4f}<extra></extra>"))
        fig.update_layout(template="plotly_white", paper_bgcolor="white", plot_bgcolor="white", height=340, margin=dict(l=45,r=25,t=35,b=40), font=dict(color="#20354A"), xaxis=dict(type="category",title="Periodo"), yaxis=dict(title=indice,gridcolor="#E5EBF0",zeroline=True,zerolinecolor="#AAB8C4",rangemode="tozero"), showlegend=False)
        st.plotly_chart(fig, use_container_width=True, theme=None, config={"displayModeBar":False})
        st.divider()
        st.subheader("Interpretación de índices")
        cols = st.columns(2)
        for i,(sigla,(nombre,descripcion,icono,color,fondo)) in enumerate(indices.items()):
            with cols[i % 2]:
                st.markdown(f"""
<div style="background:{fondo};color:{color};border-radius:14px;padding:20px;min-height:145px;margin-bottom:12px;box-sizing:border-box">
<div style="font-size:24px;font-weight:800">{icono} {sigla}</div>
<div style="font-size:16px;font-weight:700;margin:8px 0">{nombre}</div>
<div style="font-size:14px">{descripcion}</div></div>
""", unsafe_allow_html=True)
        st.caption("NDMI y NDBI son inversos entre sí con las fórmulas utilizadas en este proyecto.")
        st.divider()
        st.subheader("Número de imágenes procesadas")
        total = int(df["imagenes"].sum())
        escala = max(10, int(np.ceil(df["imagenes"].max()/10))*10)
        barras = ""
        for i,(_,fila) in enumerate(df.iterrows()):
            cantidad = int(fila["imagenes"])
            color = ["#7DAED0", "#3478A8", "#659B76"][i%3]
            barras += f'<div style="display:flex;justify-content:space-between;margin:18px 0 7px;font-weight:650"><span>{int(fila["anio"])}</span><span>{cantidad} imágenes</span></div><div style="background:#EDF2F7;border-radius:8px;height:22px;overflow:hidden"><div style="background:{color};width:{cantidad/escala*100:.4f}%;height:100%;border-radius:8px"></div></div>'
        st.markdown(f"""
<div style="background:white;border:1px solid #DFE6ED;border-radius:16px;padding:24px;color:#20354A">
<div style="font-size:28px;font-weight:800">🛰️ {total:,} imágenes</div>
<div style="font-size:13px;color:#526477">Sentinel-2 · {int(df['anio'].min())}–{int(df['anio'].max())}</div>
{barras}<div style="font-size:12px;color:#526477;margin-top:16px">Escala común: 0 a {escala} imágenes</div></div>
""", unsafe_allow_html=True)
    elif datos:
        st.warning("No hay estadísticas disponibles para mostrar.")


# =====================================================
# 9. USO DE SUELO Y MAPAS
# =====================================================

elif pagina == "Uso de suelo":

    st.header("Clasificación de uso de suelo")

    anio = st.segmented_control(
        "Selecciona el año de clasificación", BASE_YEARS,
        default=BASE_YEARS[0], key="anio_uso"
    ) or BASE_YEARS[0]

    datos = consultar_api(f"/superficies/{anio}")

    if datos:
        df = pd.DataFrame(datos["superficies"])
        st.subheader(f"Distribución de cobertura terrestre - {anio}")
        total_hectareas = df["hectareas"].sum()
        indicadores = [
            ("🗺️", "Superficie clasificada", f"{total_hectareas:,.2f}", "Hectáreas", "#28658F", "#E3F0FA"),
            ("▧", "Clases identificadas", str(df["codigo_clase"].nunique()), "Tipos de cobertura", "#2E7D32", "#E8F5E9"),
            ("📅", "Año de análisis", str(anio), "Periodo seleccionado", "#705397", "#F0EAF8")
        ]
        for col, (icono, nombre, valor, nota, color, fondo) in zip(st.columns(3), indicadores):
            with col:
                st.markdown(f"""
<div style="background:{fondo};color:{color};border-radius:15px;padding:20px;min-height:155px;box-sizing:border-box">
<div style="font-size:27px">{icono}</div>
<div style="font-size:14px;font-weight:700;margin-top:8px">{nombre}</div>
<div style="font-size:clamp(22px,2.3vw,32px);font-weight:800;overflow-wrap:anywhere">{valor}</div>
<div style="font-size:13px">{nota}</div></div>
""", unsafe_allow_html=True)
        st.divider()
        st.subheader("Superficies por categoría")
        estilos = {
            0: ("💧", "#1565C0", "#E3F2FD", "Agua"),
            1: ("🌳", "#2E7D32", "#E8F5E9", "Vegetación natural"),
            2: ("🌾", "#856400", "#FFF8D9", "Agricultura"),
            3: ("🏙️", "#C62828", "#FFEBEE", "Zona urbana"),
            4: ("⛰️", "#795548", "#EFEBE9", "Suelo desnudo")
        }
        for _, fila in df.sort_values("codigo_clase").iterrows():
            codigo = int(fila["codigo_clase"])
            icono, color, fondo, nombre = estilos[codigo]
            porcentaje = float(fila["porcentaje"])
            ancho = max(0.0, min(100.0, porcentaje))
            etiqueta = f"{porcentaje:.4f}" if porcentaje < 0.01 else f"{porcentaje:.2f}"
            st.markdown(f"""
<div style="background:white;border:1px solid #DFE6ED;border-radius:14px;padding:16px 20px;margin-bottom:10px;box-shadow:0 3px 10px #20354A09">
<div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap">
<div style="background:{fondo};color:{color};border-radius:11px;width:48px;height:48px;display:grid;place-items:center;font-size:25px">{icono}</div>
<div style="flex:1;min-width:120px"><div style="color:#20354A;font-weight:750;font-size:16px">{nombre}</div><div style="color:#526477;font-size:13px">{float(fila['hectareas']):,.2f} ha · {float(fila['km2']):,.4f} km²</div></div>
<div style="color:{color};font-weight:800;font-size:23px">{etiqueta}%</div></div>
<div role="progressbar" aria-label="{nombre}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{ancho}" style="background:{fondo};height:9px;border-radius:9px;overflow:hidden;margin-top:13px"><div style="background:{COLORES_HEX[codigo]};width:{ancho}%;height:100%;border-radius:9px"></div></div></div>
""", unsafe_allow_html=True)
        with st.expander("Ver datos técnicos"):
            st.dataframe(df, use_container_width=True, hide_index=True)

        # =====================================================
        # GRAFICA 1. DISTRIBUCION EN HECTAREAS
        # =====================================================

        st.subheader("Distribución en hectáreas")

        # Ordenar las categorías y asignar a cada una su color oficial
        df_graficas = df.sort_values("codigo_clase").copy()
        colores_barras = [
            COLORES_HEX[int(codigo)]
            for codigo in df_graficas["codigo_clase"]
        ]

        fig_hectareas = go.Figure(
            data=[
                go.Bar(
                    x=df_graficas["clase"],
                    y=df_graficas["hectareas"],
                    marker=dict(
                        color=colores_barras,
                        line=dict(color="white", width=1)
                    ),
                    text=[
                        f"{float(valor):,.2f} ha"
                        for valor in df_graficas["hectareas"]
                    ],
                    textposition="outside",
                    textfont=dict(
                        size=12,
                        color="#243B53"
                    ),
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Superficie: %{y:,.2f} ha"
                        "<extra></extra>"
                    )
                )
            ]
        )

        fig_hectareas.update_layout(
            template="plotly_white",
            height=430,
            showlegend=False,
            paper_bgcolor="white",
            plot_bgcolor="white",
            font=dict(
                family="Arial",
                color="#243B53",
                size=12
            ),
            xaxis=dict(
                title="Clase de cobertura",
                showgrid=False,
                tickangle=0
            ),
            yaxis=dict(
                title="Superficie (hectáreas)",
                showgrid=True,
                gridcolor="#E8EDF3",
                rangemode="tozero"
            ),
            margin=dict(
                l=35,
                r=25,
                t=35,
                b=65
            )
        )

        st.plotly_chart(
            fig_hectareas,
            use_container_width=True,
            theme=None,
            config={"displayModeBar": False}
        )

        # =====================================================
        # GRAFICA 2. DISTRIBUCION PORCENTUAL
        # =====================================================

        st.subheader("Distribución porcentual")

        etiquetas_porcentaje = [
            (
                f"{float(valor):.4f}%"
                if float(valor) < 0.01
                else f"{float(valor):.2f}%"
            )
            for valor in df_graficas["porcentaje"]
        ]

        fig_porcentaje = go.Figure(
            data=[
                go.Bar(
                    x=df_graficas["clase"],
                    y=df_graficas["porcentaje"],
                    marker=dict(
                        color=colores_barras,
                        line=dict(color="white", width=1)
                    ),
                    text=etiquetas_porcentaje,
                    textposition="outside",
                    textfont=dict(
                        size=12,
                        color="#243B53"
                    ),
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Porcentaje: %{y:.4f}%"
                        "<extra></extra>"
                    )
                )
            ]
        )

        fig_porcentaje.update_layout(
            template="plotly_white",
            height=430,
            showlegend=False,
            paper_bgcolor="white",
            plot_bgcolor="white",
            font=dict(
                family="Arial",
                color="#243B53",
                size=12
            ),
            xaxis=dict(
                title="Clase de cobertura",
                showgrid=False,
                tickangle=0
            ),
            yaxis=dict(
                title="Porcentaje (%)",
                showgrid=True,
                gridcolor="#E8EDF3",
                range=[0, 100]
            ),
            margin=dict(
                l=35,
                r=25,
                t=35,
                b=65
            )
        )

        st.plotly_chart(
            fig_porcentaje,
            use_container_width=True,
            theme=None,
            config={"displayModeBar": False}
        )

        st.divider()

        st.subheader("Mapa interactivo de clasificación")

        st.write(
            f"Visualización geográfica del uso de suelo para {anio}."
        )

        mostrar_mapa(
            anio,
            f"mapa_clasificacion_{anio}"
        )

        mostrar_leyenda()


# =====================================================
# 10. COMPARACION ENTRE PERIODOS
# =====================================================

elif pagina == "Comparacion":

    st.header("Comparación de uso de suelo")

    datos = consultar_api("/comparacion")

    if datos:

        df = pd.DataFrame(
            datos["comparacion"]
        )

        st.subheader("Comparación de superficies")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        columnas_anios = [
            str(anio)
            for anio in BASE_YEARS
        ]

        if all(
            columna in df.columns
            for columna in columnas_anios
        ):

            st.subheader("Evolución por categoría")

            df_grafica = df.set_index("clase")[
                columnas_anios
            ]

            st.bar_chart(df_grafica)

            st.divider()

            st.subheader("Cambios de superficie")

            clase_seleccionada = st.selectbox(
                "Selecciona una categoría",
                df["clase"].tolist()
            )

            fila = df[
                df["clase"] == clase_seleccionada
            ].iloc[0]

            valores = [
                float(fila[columna])
                for columna in columnas_anios
            ]

            cambio = valores[-1] - valores[0]

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Superficie 2024",
                f"{valores[0]:,.2f} ha"
            )

            c2.metric(
                "Superficie 2026",
                f"{valores[2]:,.2f} ha"
            )

            c3.metric(
                "Cambio 2024–2026",
                f"{cambio:+,.2f} ha"
            )

            st.caption(
                "El cambio representa la diferencia entre "
                "las superficies clasificadas de ambos periodos."
            )

        st.divider()

        st.subheader("Comparación visual de mapas")

        col1, col2 = st.columns(2)

        with col1:

            anio_1 = st.selectbox(
                "Primer periodo",
                BASE_YEARS,
                index=0,
                key="comparacion_anio_1"
            )

        with col2:

            anio_2 = st.selectbox(
                "Segundo periodo",
                BASE_YEARS,
                index=2,
                key="comparacion_anio_2"
            )

        if anio_1 == anio_2:

            st.warning(
                "Selecciona dos años diferentes para comparar."
            )

        else:

            col1, col2 = st.columns(2)

            with col1:

                st.markdown(f"#### Mapa {anio_1}")

                mostrar_mapa(
                    anio_1,
                    f"comparacion_mapa_{anio_1}"
                )

            with col2:

                st.markdown(f"#### Mapa {anio_2}")

                mostrar_mapa(
                    anio_2,
                    f"comparacion_mapa_{anio_2}"
                )

            mostrar_leyenda()



# =====================================================
# 11. PREDICCION RANDOM FOREST
# =====================================================

elif pagina == "Prediccion":

    st.header("Predicción geográfica de uso de suelo")
    st.write("Selecciona una ubicación para conocer su cobertura terrestre mediante Random Forest.")

    def nota_geografica(titulo, mensaje, tipo="info"):
        colores = {
            "info": ("#EAF3FB", "#3478A8", "#244665", "ℹ"),
            "success": ("#E8F5E9", "#4D8065", "#245638", "✓"),
            "warning": ("#FFF4DE", "#C58A43", "#795018", "⚠")
        }
        fondo, borde, texto, icono = colores[tipo]
        st.markdown(f"""
<div style="display:flex;align-items:flex-start;gap:14px;background:{fondo};border:1px solid {borde}55;border-left:4px solid {borde};border-radius:12px;padding:18px 20px;margin:8px 0 20px;line-height:1.55;">
    <div style="font-size:22px;color:{borde};font-weight:700;flex-shrink:0;">{icono}</div>
    <div style="color:{texto};">
        <div style="font-size:16px;font-weight:750;color:{texto};margin-bottom:5px;">{titulo}</div>
        <div style="font-size:14px;color:{texto};">{mensaje}</div>
    </div>
</div>
""", unsafe_allow_html=True)

    nota_geografica(
        "Área de cobertura",
        "Las predicciones solo están disponibles dentro del contorno azul de Nopalucan de la Granja, Puebla."
    )

    st.subheader("Periodo de análisis")
    col_anio, col_info = st.columns([1, 2])
    with col_anio:
        anio_geo = st.selectbox(
            "Periodo satelital",
            BASE_YEARS,
            index=1,
            key="anio_prediccion_geografica"
        )
    with col_info:
        nota_geografica(
            f"Imágenes satelitales · {anio_geo}",
            "Se utilizarán los datos Sentinel-2 del periodo seleccionado."
        )
    st.divider()

    try:
        geojson_nopalucan, bounds_nopalucan = cargar_limite_nopalucan()
        poligono_nopalucan = shape(geojson_nopalucan)
    except Exception as error:
        st.error(f"No se pudo cargar el limite municipal desde Google Earth Engine: {error}")
        st.stop()

    if "punto_prediccion_agrointel" not in st.session_state:
        st.session_state.punto_prediccion_agrointel = None
    if "ultimo_clic_procesado_agrointel" not in st.session_state:
        st.session_state.ultimo_clic_procesado_agrointel = None
    if "mensaje_punto_fuera_agrointel" not in st.session_state:
        st.session_state.mensaje_punto_fuera_agrointel = False

    punto_guardado = st.session_state.punto_prediccion_agrointel
    min_lon, min_lat, max_lon, max_lat = bounds_nopalucan
    centro_municipio = [
        float(poligono_nopalucan.representative_point().y),
        float(poligono_nopalucan.representative_point().x)
    ]

    mapa_prediccion = folium.Map(
        location=centro_municipio,
        zoom_start=12,
        min_zoom=11,
        max_zoom=19,
        control_scale=True,
        tiles=None,
        prefer_canvas=True
    )

    # La vista inicial intenta mostrar una composicion RGB real de Sentinel-2
    # correspondiente al año seleccionado. Si GEE no responde, se usa Esri.
    sentinel_disponible = False
    cantidad_imagenes_sentinel = 0
    try:
        with st.spinner(f"Preparando imagen satelital Sentinel-2 de {anio_geo}..."):
            url_sentinel, cantidad_imagenes_sentinel = obtener_url_sentinel2_nopalucan(
                anio_geo, geojson_nopalucan
            )
        folium.TileLayer(
            tiles=url_sentinel,
            attr="Google Earth Engine · Copernicus Sentinel-2 SR Harmonized",
            name=f"Sentinel-2 {anio_geo} · color natural",
            overlay=False,
            control=True,
            show=True,
            max_zoom=18
        ).add_to(mapa_prediccion)
        sentinel_disponible = True
    except Exception as error_sentinel:
        st.warning(
            "No se pudo cargar la composición Sentinel-2 como fondo del mapa. "
            "Se mostrará una imagen satelital de respaldo. "
            f"Detalle: {error_sentinel}"
        )

    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles © Esri — Source: Esri, Maxar, Earthstar Geographics, and the GIS User Community",
        name="Imagen satelital de respaldo",
        overlay=False,
        control=True,
        show=not sentinel_disponible,
        max_zoom=19
    ).add_to(mapa_prediccion)
    folium.TileLayer(
        "OpenStreetMap",
        name="Mapa de calles",
        overlay=False,
        control=True,
        show=False
    ).add_to(mapa_prediccion)

    # Contorno municipal visible y resaltado.
    folium.GeoJson(
        geojson_nopalucan,
        name="Limite de Nopalucan",
        style_function=lambda feature: {
            "color": "#00A6D6",
            "weight": 4,
            "opacity": 1,
            "fillColor": "#38BDF8",
            "fillOpacity": 0.08
        },
        highlight_function=lambda feature: {
            "color": "#F59E0B",
            "weight": 5,
            "fillOpacity": 0.12
        },
        tooltip="Limite municipal de Nopalucan de la Granja"
    ).add_to(mapa_prediccion)

    if punto_guardado:
        folium.Marker(
            [punto_guardado["latitud"], punto_guardado["longitud"]],
            tooltip="Punto seleccionado para prediccion",
            popup=(
                f'Latitud: {punto_guardado["latitud"]:.7f}<br>'
                f'Longitud: {punto_guardado["longitud"]:.7f}'
            ),
            icon=folium.Icon(color="green", icon="crosshairs", prefix="fa")
        ).add_to(mapa_prediccion)

    folium.LayerControl(collapsed=True).add_to(mapa_prediccion)
    mapa_prediccion.fit_bounds(
        [[min_lat, min_lon], [max_lat, max_lon]],
        padding=(18, 18)
    )

    # El mapa puede desplazarse para explorar el entorno; la seleccion
    # continua restringida al poligono municipal mediante Shapely y la API.

    st.subheader("01. Selecciona un terreno dentro de Nopalucan")
    evento_mapa = st_folium(
        mapa_prediccion,
        height=540,
        use_container_width=True,
        key="mapa_seleccion_prediccion_agrointel",
        returned_objects=["last_clicked"]
    )

    if evento_mapa and evento_mapa.get("last_clicked"):
        clic = evento_mapa["last_clicked"]
        lat_clic = float(clic["lat"])
        lon_clic = float(clic["lng"])
        firma_clic = (round(lat_clic, 7), round(lon_clic, 7))

        if firma_clic != st.session_state.ultimo_clic_procesado_agrointel:
            st.session_state.ultimo_clic_procesado_agrointel = firma_clic
            punto_clic = Point(lon_clic, lat_clic)

            if poligono_nopalucan.covers(punto_clic):
                st.session_state.punto_prediccion_agrointel = {
                    "latitud": lat_clic,
                    "longitud": lon_clic
                }
                st.session_state.mensaje_punto_fuera_agrointel = False
                st.session_state.pop("resultado_geo_agrointel", None)
                st.session_state.pop("punto_resultado_geo_agrointel", None)
                st.session_state.pop("anio_resultado_geo_agrointel", None)
                st.rerun()
            else:
                st.session_state.punto_prediccion_agrointel = None
                st.session_state.mensaje_punto_fuera_agrointel = True
                st.session_state.pop("resultado_geo_agrointel", None)
                st.session_state.pop("punto_resultado_geo_agrointel", None)
                st.session_state.pop("anio_resultado_geo_agrointel", None)

    if st.session_state.mensaje_punto_fuera_agrointel:
        nota_geografica(
            "Punto fuera del área de cobertura",
            "Selecciona una ubicación dentro del contorno azul de Nopalucan.",
            "warning"
        )

    punto_guardado = st.session_state.punto_prediccion_agrointel
    if punto_guardado:
        nota_geografica(
            "Ubicación válida",
            "El punto seleccionado se encuentra dentro de Nopalucan.",
            "success"
        )
        c_lat, c_lon = st.columns(2)
        c_lat.metric("Latitud", f'{punto_guardado["latitud"]:.7f}')
        c_lon.metric("Longitud", f'{punto_guardado["longitud"]:.7f}')
    else:
        if not st.session_state.mensaje_punto_fuera_agrointel:
            nota_geografica(
                "Selecciona una ubicación",
                "Haz clic dentro del contorno azul del mapa para habilitar el botón Clasificar terreno."
            )

    col_clasificar, col_limpiar = st.columns([3, 1])
    with col_clasificar:
        ejecutar_geo = st.button(
            "Clasificar terreno seleccionado",
            type="primary",
            use_container_width=True,
            disabled=punto_guardado is None,
            key="ejecutar_prediccion_geografica"
        )
    with col_limpiar:
        limpiar_punto = st.button(
            "Limpiar punto",
            use_container_width=True,
            key="limpiar_punto_geografico"
        )

    if limpiar_punto:
        st.session_state.punto_prediccion_agrointel = None
        st.session_state.mensaje_punto_fuera_agrointel = False
        st.session_state.pop("resultado_geo_agrointel", None)
        st.session_state.pop("punto_resultado_geo_agrointel", None)
        st.session_state.pop("anio_resultado_geo_agrointel", None)
        st.rerun()

    if ejecutar_geo and punto_guardado:
        # Segunda validacion local inmediatamente antes de llamar a FastAPI.
        punto_validar = Point(
            punto_guardado["longitud"],
            punto_guardado["latitud"]
        )
        if not poligono_nopalucan.covers(punto_validar):
            st.session_state.punto_prediccion_agrointel = None
            st.error("Punto fuera del area de cobertura. No se puede realizar la prediccion.")
            st.stop()

        with st.spinner(
            f"Consultando Sentinel-2 {anio_geo}, calculando indices y ejecutando Random Forest..."
        ):
            resultado_geo = enviar_prediccion_geografica(
                punto_guardado["latitud"],
                punto_guardado["longitud"],
                anio_geo
            )

        if resultado_geo:
            st.session_state.resultado_geo_agrointel = resultado_geo
            st.session_state.punto_resultado_geo_agrointel = dict(punto_guardado)
            st.session_state.anio_resultado_geo_agrointel = anio_geo

    resultado_geo = st.session_state.get("resultado_geo_agrointel")
    if resultado_geo:
        st.divider()
        st.subheader("02. Resultado de la clasificacion")
        clase_geo = resultado_geo.get("nombre_clase", "No disponible")
        codigo_geo = resultado_geo.get("clase_predicha", "-")
        prob_geo = resultado_geo.get("probabilidades", {})
        punto_resultado = st.session_state.get(
            "punto_resultado_geo_agrointel", punto_guardado
        )
        anio_resultado = st.session_state.get(
            "anio_resultado_geo_agrointel", anio_geo
        )

        st.success("Prediccion geografica realizada y guardada por la API.")
        r1, r2, r3 = st.columns(3)
        r1.metric("Clase predicha", clase_geo)
        r2.metric("Codigo de clase", codigo_geo)
        r3.metric("Periodo analizado", anio_resultado)

        if punto_resultado:
            st.caption(
                f'Ubicacion analizada: {punto_resultado["latitud"]:.7f}, '
                f'{punto_resultado["longitud"]:.7f}'
            )
        st.caption(
            f'ID de prediccion: {resultado_geo.get("id", "-")} · '
            f'Modelo: {resultado_geo.get("version_modelo", "-")} · '
            f'Guardado en PostgreSQL: '
            f'{"Si" if resultado_geo.get("guardado_en_postgresql") else "No confirmado"}'
        )

        if prob_geo:
            df_prob_geo = pd.DataFrame(
                [(nombre, float(valor) * 100) for nombre, valor in prob_geo.items()],
                columns=["Clase", "Probabilidad (%)"]
            ).sort_values("Probabilidad (%)", ascending=False)
            fig_geo = go.Figure(go.Bar(
                x=df_prob_geo["Probabilidad (%)"],
                y=df_prob_geo["Clase"],
                orientation="h",
                text=[f"{v:.2f}%" for v in df_prob_geo["Probabilidad (%)"]],
                textposition="auto",
                marker=dict(color=[COLORES_HEX.get(i, "#3478A8") for i in range(5)])
            ))
            fig_geo.update_layout(
                title="Probabilidad por clase de cobertura",
                xaxis_title="Probabilidad (%)",
                yaxis_title="Clase",
                xaxis=dict(range=[0, 100]),
                height=360,
                margin=dict(l=10, r=10, t=55, b=10)
            )
            st.plotly_chart(fig_geo, use_container_width=True)

    with st.expander("Prediccion manual (opcion avanzada)"):
        st.write(
            "Si ya cuentas con las bandas e indices de una muestra, "
            "puedes introducirlos manualmente como en la version anterior."
        )
        bandas_manual = [
            ("B2", 0.09055), ("B3", 0.1208), ("B4", 0.1314),
            ("B8", 0.2262), ("B11", 0.2068), ("B12", 0.1427)
        ]
        indices_manual = [
            ("NDVI", 0.265101), ("NDMI", 0.044804), ("NDWI", -0.303746)
        ]
        valores_manual = {}
        cols_manual = st.columns(3)
        for i, (nombre, inicial) in enumerate(bandas_manual):
            with cols_manual[i % 3]:
                valores_manual[nombre] = st.number_input(
                    nombre, value=float(inicial), step=0.001,
                    format="%.6f", key=f"manual_{nombre}"
                )
        cols_indices = st.columns(3)
        for i, (nombre, inicial) in enumerate(indices_manual):
            with cols_indices[i % 3]:
                valores_manual[nombre] = st.number_input(
                    nombre, min_value=-1.0, max_value=1.0,
                    value=float(inicial), step=0.001,
                    format="%.6f", key=f"manual_{nombre}"
                )
        if st.button("Realizar prediccion manual", key="ejecutar_manual"):
            resultado_manual = enviar_prediccion(valores_manual)
            if resultado_manual:
                st.success("Prediccion manual realizada y guardada.")
                m1, m2 = st.columns(2)
                m1.metric("Clase predicha", resultado_manual.get("nombre_clase", "-"))
                m2.metric("Codigo de clase", resultado_manual.get("clase_predicha", "-"))
                probs_manual = resultado_manual.get("probabilidades", {})
                if probs_manual:
                    df_manual = pd.DataFrame(
                        [(k, float(v) * 100) for k, v in probs_manual.items()],
                        columns=["Clase", "Probabilidad (%)"]
                    )
                    st.bar_chart(df_manual.set_index("Clase"))
                st.caption(
                    f'ID: {resultado_manual.get("id", "-")} · '
                    f'Modelo: {resultado_manual.get("version_modelo", "-")}'
                )


elif pagina == "Historial":

    st.header("Historial de predicciones")

    st.markdown("""
    <p style="color:#64748B; font-size:15px;">
        Consulta las clasificaciones realizadas por el modelo
        Random Forest y revisa los registros almacenados.
    </p>
    """, unsafe_allow_html=True)

    datos = consultar_api(
        "/predicciones?limite=100"
    )

    if datos:

        # =============================================
        # TOTAL DE PREDICCIONES
        # =============================================

        st.markdown("""
        <div style="
            background:#FFFFFF;
            border:1px solid #D9E4EF;
            border-left:5px solid #347FB5;
            border-radius:12px;
            padding:20px;
            margin:15px 0 25px;
        ">
            <div style="
                color:#64748B;
                font-size:14px;
                font-weight:600;
            ">
                TOTAL DE PREDICCIONES REGISTRADAS
            </div>
            <div style="
                color:#193B5A;
                font-size:34px;
                font-weight:800;
                margin-top:5px;
            ">
                {}
            </div>
        </div>
        """.format(datos["total"]), unsafe_allow_html=True)

        registros = datos["predicciones"]

        if registros:

            # =============================================
            # PREPARAR INFORMACION
            # =============================================

            df = pd.DataFrame([
                {
                    "ID": registro["id"],
                    "Fecha": registro["fecha_prediccion"],
                    "Clase": registro["nombre_clase"],
                    "Código": registro["clase_predicha"],
                    "Modelo": registro["version_modelo"]
                }
                for registro in registros
            ])

            # =============================================
            # COLORES DE LAS CLASES
            # =============================================

            COLORES_HISTORIAL = {
                "Agua": "#2585D8",
                "Vegetacion natural": "#31834B",
                "Agricultura": "#E4B92E",
                "Zona urbana": "#DB4848",
                "Suelo desnudo": "#987665"
            }

            # =============================================
            # ENCABEZADO
            # =============================================

            st.subheader("Registros de clasificación")

            st.caption(
                "Se muestran las últimas predicciones "
                "registradas en el sistema."
            )

            # =============================================
            # TARJETAS DE PREDICCIONES
            # =============================================

            for registro in registros:

                clase = registro["nombre_clase"]

                color = COLORES_HISTORIAL.get(
                    clase,
                    "#64748B"
                )

                with st.container(border=True):

                    col1, col2, col3, col4 = st.columns(
                        [0.7, 2.2, 1.2, 1]
                    )

                    with col1:

                        st.markdown(
                            f"""
                            <div style="
                                background:#EAF3FB;
                                border-radius:9px;
                                padding:12px 5px;
                                text-align:center;
                            ">
                                <span style="
                                    color:#347FB5;
                                    font-size:12px;
                                    font-weight:600;
                                ">ID</span>
                                <div style="
                                    color:#193B5A;
                                    font-size:21px;
                                    font-weight:800;
                                ">
                                    {registro["id"]}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    with col2:

                        st.markdown(
                            f"""
                            <div style="padding:5px 0;">
                                <div style="
                                    color:#64748B;
                                    font-size:12px;
                                    margin-bottom:7px;
                                ">
                                    CLASE IDENTIFICADA
                                </div>
                                <span style="
                                    display:inline-block;
                                    background:{color}18;
                                    color:{color};
                                    border:1px solid {color};
                                    border-radius:20px;
                                    padding:6px 13px;
                                    font-size:13px;
                                    font-weight:700;
                                ">
                                    {clase}
                                </span>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    with col3:

                        st.markdown(
                            f"""
                            <div style="padding:5px 0;">
                                <div style="
                                    color:#64748B;
                                    font-size:12px;
                                    margin-bottom:7px;
                                ">
                                    CÓDIGO DE CLASE
                                </div>
                                <div style="
                                    color:#193B5A;
                                    font-size:20px;
                                    font-weight:700;
                                ">
                                    {registro["clase_predicha"]}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    with col4:

                        st.markdown(
                            f"""
                            <div style="padding:5px 0;">
                                <div style="
                                    color:#64748B;
                                    font-size:12px;
                                    margin-bottom:7px;
                                ">
                                    MODELO
                                </div>
                                <div style="
                                    color:#193B5A;
                                    font-size:16px;
                                    font-weight:700;
                                ">
                                    {registro["version_modelo"]}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    st.caption(
                        f'Fecha de registro: '
                        f'{registro["fecha_prediccion"]}'
                    )

            # =============================================
            # DESCARGAR HISTORIAL
            # =============================================

            st.divider()

            st.subheader("Exportar registros")

            st.write(
                "Descarga el historial de clasificaciones "
                "en formato CSV."
            )

            st.download_button(
                label="Descargar historial CSV",
                data=df.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="historial_agrointel.csv",
                mime="text/csv",
                use_container_width=True
            )

        else:

            st.info(
                "Todavía no existen predicciones registradas."
            )



# =====================================================
# 13. PIE DE PAGINA
# =====================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    padding:15px;
    color:#66806D;
">
    <strong>AgroIntel-Nopalucan</strong><br>
    Sentinel-2 | Random Forest | FastAPI | PostgreSQL<br>
    Sistema de monitoreo y clasificación de uso de suelo
</div>
""", unsafe_allow_html=True)




