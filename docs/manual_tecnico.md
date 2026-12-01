# Manual técnico – AgroIntel-Nopalucan

## 1. Introducción

Este manual describe los procedimientos técnicos necesarios para instalar, configurar y ejecutar AgroIntel-Nopalucan.

El sistema está desarrollado en Python y utiliza servicios de AWS, Google Earth Engine, FastAPI, Streamlit y PostgreSQL.

## 2. Requisitos del sistema

### Software y herramientas

- Python 3.13.
- Git.
- Visual Studio Code.
- PostgreSQL.
- Cuenta de Amazon Web Services.
- Acceso a Google Earth Engine.
- Navegador web moderno.

### Servicios en la nube

- Amazon EC2 con Ubuntu.
- Amazon S3.
- Google Earth Engine.

## 3. Estructura del proyecto

```text
AgroIntel-Nopalucan/
│
├── api/
├── backend/
├── datos/
├── docs/
├── frontend/
├── infraestructura/
├── modelos/
├── pipelines/
├── resultados/
├── tests/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 4. Instalación local

### 4.1. Obtener el proyecto

Clonar el repositorio:

```bash
git clone https://github.com/javiersanchezbenitez03-eng/AgroIntel-Nopalucan.git
```

Ingresar al directorio:

```bash
cd AgroIntel-Nopalucan
```

### 4.2. Crear entorno virtual

En Windows:

```powershell
python -m venv .venv
```

Activar el entorno:

```powershell
.venv\Scripts\Activate.ps1
```

### 4.3. Instalar dependencias

```powershell
pip install -r requirements.txt
```

## 5. Configuración de variables de entorno

Crear el archivo `.env` a partir de `.env.example`.

```powershell
Copy-Item .env.example .env
```

Configurar las variables necesarias:

- `APP_NAME`: nombre del sistema.
- `AWS_REGION`: región de AWS.
- `S3_BUCKET`: nombre del bucket.
- `GEE_PROJECT_ID`: identificador del proyecto de Google Earth Engine.
- `DATABASE_URL`: cadena de conexión PostgreSQL.
- `API_URL`: dirección del backend.

También deben configurarse las credenciales AWS necesarias cuando se utilice Amazon S3.

**Importante:** no publicar el archivo `.env` ni compartir credenciales de acceso.

## 6. Configuración de Google Earth Engine

El sistema utiliza Google Earth Engine para consultar y procesar imágenes Sentinel-2.

Es necesario:

1. Contar con una cuenta autorizada de Google Earth Engine.
2. Disponer de un proyecto de Google Cloud configurado.
3. Configurar el identificador del proyecto en `GEE_PROJECT_ID`.
4. Autenticar el acceso desde el entorno donde se ejecutará el sistema.

La disponibilidad de las funciones geográficas depende de que la autenticación y los permisos sean correctos.

## 7. Base de datos PostgreSQL

PostgreSQL se utiliza para almacenar información relacionada con las predicciones y los registros del sistema.

La conexión se configura mediante la variable `DATABASE_URL`.

Es necesario tener el servicio PostgreSQL activo y disponer de una base de datos y un usuario con los permisos correspondientes.

## 8. Ejecución del backend

El backend utiliza FastAPI y Uvicorn.

Para iniciar el servidor local:

```powershell
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

La documentación interactiva de la API se encuentra en:

```text
http://127.0.0.1:8000/docs
```

El esquema OpenAPI puede consultarse en:

```text
http://127.0.0.1:8000/openapi.json
```

## 9. Ejecución del frontend

La interfaz web está desarrollada con Streamlit.

Para iniciar la aplicación:

```powershell
python -m streamlit run frontend/app.py
```

La dirección local predeterminada es:

```text
http://localhost:8501
```

## 10. Despliegue en AWS EC2

El sistema se encuentra desplegado en una instancia EC2 con Ubuntu.

La estructura de trabajo en el servidor es:

```text
/home/ubuntu/AgroIntel-Nopalucan
```

Los servicios principales se administran mediante systemd.

### Backend

Consultar el estado:

```bash
sudo systemctl status agrointel-api
```

Reiniciar:

```bash
sudo systemctl restart agrointel-api
```

Consultar registros:

```bash
sudo journalctl -u agrointel-api -n 50 --no-pager
```

### Frontend

Consultar el estado:

```bash
sudo systemctl status agrointel-frontend
```

Reiniciar:

```bash
sudo systemctl restart agrointel-frontend
```

Consultar registros:

```bash
sudo journalctl -u agrointel-frontend -n 50 --no-pager
```

Los servicios están configurados para iniciar automáticamente cuando se inicia la instancia EC2.

## 11. Puertos utilizados

| Servicio | Puerto |
|---|---:|
| FastAPI | 8000 |
| Streamlit | 8501 |
| PostgreSQL | 5432 |

El acceso externo depende de la configuración de red, reglas de seguridad y exposición de cada servicio.

## 12. Verificación del funcionamiento

Para comprobar el funcionamiento del sistema se recomienda:

1. Verificar que la instancia EC2 esté activa.
2. Comprobar el estado de los servicios.
3. Verificar la conexión con PostgreSQL.
4. Comprobar la autenticación de Google Earth Engine.
5. Abrir la interfaz Streamlit.
6. Consultar la documentación Swagger de FastAPI.
7. Realizar una predicción geográfica.
8. Comprobar que los resultados se almacenen correctamente.

## 13. Consideraciones técnicas

El funcionamiento completo depende de la disponibilidad de los servicios externos y de la correcta configuración de las credenciales.

Las credenciales temporales de AWS Academy pueden requerir actualización cuando expiran.

La autenticación de Google Earth Engine debe estar disponible en el entorno de ejecución del servidor.

Los modelos entrenados deben encontrarse en la ubicación esperada por los scripts de predicción.