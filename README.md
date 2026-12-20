# FinPlus Analytics Challenge

Solución de analítica de clientes para FinPlus: pipeline de datos en PySpark, control de calidad, análisis exploratorio, modelo de riesgo de incumplimiento contractual y dashboard ejecutivo en Tableau.

**Asignatura:** Fundamentos de Big Data · Grado en Ciencia de Datos · Universidad Europea · Curso 2026-2027
**Equipo:** Iñigo Erce · Andrea Belaunzaran · Anastasia Laguera

---

## Contenido

1. [Requisitos](#1-requisitos)
2. [Instalación y ejecución paso a paso](#2-instalación-y-ejecución-paso-a-paso)
3. [Estructura del repositorio](#3-estructura-del-repositorio)
4. [Qué produce cada etapa](#4-qué-produce-cada-etapa)
5. [Documentación](#5-documentación)
6. [Trazabilidad de los checkpoints](#6-trazabilidad-de-los-checkpoints)
7. [Problemas frecuentes](#7-problemas-frecuentes)

## 1. Requisitos

| Software | Versión probada | Para qué |
|---|---|---|
| Docker Desktop | 4.x (con WSL 2 en Windows) | Ejecutar el entorno de Spark |
| Git o GitHub Desktop | Cualquiera reciente | Descargar el repositorio |
| Navegador web | Chrome, Edge o Firefox | Usar Jupyter Lab |
| Tableau Desktop o Tableau Public | 2024 o posterior | Abrir el dashboard |

- **Memoria:** al menos 8 GB de RAM en el equipo (Spark se configura con 4 GB).
- **Disco:** unos 6 GB libres (imagen de Docker de ~4 GB más los datos).
- **No hace falta instalar Python, Java ni Spark:** todo va dentro del contenedor.

El entorno usa la imagen `quay.io/jupyter/pyspark-notebook:spark-3.5.3` (Spark 3.5.3), con la versión fijada para que todos los miembros del equipo y el profesorado ejecuten exactamente lo mismo.

## 2. Instalación y ejecución paso a paso

### 2.1 Descargar el repositorio
```bash
git clone https://github.com/andreacarusso/finplus-analytics.git
cd finplus-analytics
```

### 2.2 Copiar los datos
Los datos **no están en el repositorio** (son datos de FinPlus y superan el límite de tamaño de GitHub). Crea la carpeta `data/raw/` dentro del proyecto (no existe al clonar, porque `data/` no se sube a GitHub) y copia en ella estos tres ficheros del ZIP *DATA - FinPlus Analytics Challenge*:

```
data/raw/CLIENTS.csv
data/raw/BEHAVIOURAL.csv
data/raw/Data_Dictionary.xlsx
```

### 2.3 Arrancar el entorno
Con Docker Desktop abierto, desde la carpeta del proyecto:
```bash
docker compose up --build
```
La primera vez tarda entre 5 y 15 minutos (descarga de la imagen). Cuando termine, la terminal mostrará un enlace como `http://127.0.0.1:8888/lab?token=...`. Ábrelo en el navegador.

### 2.4 Ejecutar el pipeline

**Opción A: todo de una vez (recomendada para reproducir).** Abre **otra** terminal en la carpeta del proyecto y ejecuta:
```bash
docker compose exec pyspark python /home/jovyan/work/src/run_pipeline.py
```
El script ejecuta los notebooks en orden, guarda sus salidas y se detiene si alguno falla. Las etapas de ETL (01 a 03) tardan unos **5 minutos** en total en un portátil con Windows y Docker Desktop.

**Opción B: notebook a notebook.** En Jupyter Lab, abre `work/notebooks/` y ejecuta cada notebook en orden con *Kernel → Restart Kernel and Run All Cells*:

| Orden | Notebook | Tiempo aproximado |
|---|---|---|
| 1 | `01_ingesta_bronze.ipynb` | ~50 s |
| 2 | `02_calidad_silver.ipynb` | ~174 s |
| 3 | `03_integracion_gold.ipynb` | ~112 s |
| 4 | `04_eda_kpis.ipynb` | ~161 s  |
| 5 | `05_ml_baselines.ipynb` | ~56 s |
| 6 | `06_ml_experimentos.ipynb` | ~38 min |

**Total: ~48 min** (el notebook 06 entrena 8 modelos con validación cruzada).

> Los notebooks deben ejecutarse **en orden**: cada uno lee lo que guarda el anterior.

> Las métricas de `reports/` son las de la ejecución final del 20 de diciembre. Si se vuelve a ejecutar en otro equipo, la partición train/test (semilla 42) puede variar ligeramente según los núcleos del equipo y las métricas pueden cambiar dentro de sus intervalos de confianza. El KPI 6 del notebook 04 lee `reports/metricas_ml.csv`, que genera el notebook 06 y ya está incluido en el repositorio.

### 2.5 Abrir el dashboard
Abre `dashboard/finplus.twbx` con Tableau. Si no tienes Tableau, la exportación está en `dashboard/finplus_dashboard.pdf`.

### 2.6 Apagar el entorno
En la terminal donde se ejecuta Docker, pulsa `Ctrl + C`, o ejecuta `docker compose down`.

## 3. Estructura del repositorio

```
finplus-analytics/
├── README.md                     ← este documento
├── docker-compose.yml            ← servicio: puerto 8888, volumen del proyecto y PYTHONPATH de PySpark
├── docker/
│   ├── Dockerfile                ← imagen PySpark con versión fijada
│   └── requirements.txt          ← librerías adicionales
├── src/
│   └── run_pipeline.py           ← ejecuta todos los notebooks en orden
├── notebooks/                    ← código del proyecto, con salidas ejecutadas
├── data/                         ← NO se sube a GitHub (.gitignore)
│   ├── raw/                      ← ficheros originales de FinPlus
│   └── processed/
│       ├── bronze/               ← copia fiel en Parquet
│       ├── silver/               ← datos limpios y tipados
│       └── gold/                 ← tabla analítica y CSV para Tableau
├── reports/                      ← informe de calidad y resultados
├── dashboard/                    ← dashboard de Tableau y su exportación
└── docs/                         ← planteamiento, arquitectura, KPIs, ML, memoria y presentación
```

## 4. Qué produce cada etapa

| Etapa | Entrada | Salida | Verificación |
|---|---|---|---|
| Bronze | `data/raw/*.csv` | `data/processed/bronze/{clients, behavioural}` | 162.977 y 1.724.854 filas; 0 filas que no encajan con el esquema |
| Calidad | Bronze | `reports/calidad_controles.csv`, `reports/calidad_nulos_clients.csv` | 67 controles: 46 incidencias y 21 OK |
| Silver | Bronze | `data/processed/silver/{clients, behavioural}` | Mismo número de filas que bronze (`assert`) |
| Gold | Silver | `data/processed/gold/clientes_gold`, `gold/tableau/clientes.csv`, `gold/tableau/tarjetas_mensual.csv` | 162.977 filas, 81 columnas, `CLIENT_ID` único (`assert`) |

## 5. Documentación

| Documento | Contenido |
|---|---|
| [`docs/01_planteamiento_negocio.md`](docs/01_planteamiento_negocio.md) | Problema, objetivos, preguntas, hipótesis, alcance y criterios de éxito |
| [`docs/02_arquitectura.md`](docs/02_arquitectura.md) | Diagrama, capas, tecnologías, compromisos y organización del equipo |
| [`reports/informe_calidad.md`](reports/informe_calidad.md) | 24 incidencias documentadas con evidencia, impacto y tratamiento |
| `docs/03_kpis.md` | Definición de los KPIs |
| `docs/04_diseno_ml.md` | Formulación, baselines, métricas, validación y fuga de información |
| `docs/memoria_tecnica.pdf` | Memoria técnica completa |
| `docs/presentacion.pdf` | Presentación ejecutiva |

## 6. Trazabilidad de los checkpoints

| Checkpoint | Evidencia en el repositorio |
|---|---|
| CP1 · Planteamiento de negocio | `docs/01_planteamiento_negocio.md` |
| CP2 · Arquitectura y planificación | `docs/02_arquitectura.md` |
| CP3 · Entorno y colaboración | `docker/`, `docker-compose.yml`, este README, historial de commits de los tres miembros |
| CP4 · Procesamiento y exploración | `notebooks/01` a `04`, `reports/` |
| CP5 · Machine Learning | `notebooks/05` y `06`, `docs/04_diseno_ml.md` |
| CP6 · Comunicación ejecutiva | `dashboard/`, `docs/03_kpis.md` |
| CP7 · Integración y defensa | `docs/memoria_tecnica.pdf`, `docs/presentacion.pdf`, `src/run_pipeline.py` |

## 7. Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `Py4JError: ... does not exist in the JVM` o `Answer from Java side is empty` | Spark se ha detenido (suspensión del equipo o falta de memoria) | *Kernel → Restart Kernel* y volver a ejecutar todas las celdas |
| `NameError: name 'clients' is not defined` | Se ha ejecutado una celda suelta tras reiniciar el kernel | *Run → Run All Cells* |
| `Path does not exist: .../data/raw/CLIENTS.csv` | Faltan los datos | Copiar los ficheros en `data/raw/` (paso 2.2) |
| `ModuleNotFoundError: No module named 'pyspark'` al usar `run_pipeline.py` | El contenedor no tiene la variable `PYTHONPATH` | Comprobar que `docker-compose.yml` incluye el bloque `environment` y reiniciar con `docker compose up` |
| `port is already allocated` (8888) | Otro Jupyter está usando el puerto | Cerrar el otro Jupyter o cambiar `"8888:8888"` por `"8889:8888"` en `docker-compose.yml` |
| El notebook aparece con "Select Kernel" | Se ha abierto en VS Code | Ejecutar los notebooks en Jupyter Lab, desde el navegador |

---

*Los datos de FinPlus están seudonimizados. No se ha intentado identificar a ninguna persona ni se publican datos fuera de este repositorio.*
