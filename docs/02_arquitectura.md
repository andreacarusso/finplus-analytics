# 2. Arquitectura y organización · FinPlus Analytics Challenge

**Equipo:** Iñigo Erce · Andrea Belaunzaran · Anastasia Laguera
**Checkpoint:** 2 · Diseño de arquitectura y planificación
**Versión:** 1.0 · diciembre de 2026

---

## 2.1 Visión general

La solución es una **arquitectura batch por capas** (patrón *medallion*: bronze, silver y gold), ejecutada en local con **PySpark dentro de Docker**. Los datos se procesan en lotes porque los ficheros de FinPlus son extracciones estáticas: no hay un flujo continuo de eventos que justifique el procesamiento en tiempo real.

```mermaid
flowchart LR
    subgraph FUENTES["Fuentes (FinPlus)"]
        A1[CLIENTS.csv<br/>162.977 filas]
        A2[BEHAVIOURAL.csv<br/>1.724.854 filas]
        A3[Data_Dictionary.xlsx]
    end

    subgraph DOCKER["Contenedor Docker · PySpark 3.5.3 + Jupyter"]
        B[Bronze<br/>Parquet<br/>copia fiel + trazabilidad]
        Q{{Controles de calidad<br/>67 controles}}
        S[Silver<br/>Parquet<br/>tipado + FLAG_*<br/>BEHAVIOURAL particionado por año]
        G[Gold<br/>Parquet<br/>1 fila por cliente<br/>81 columnas]
        M[Modelado<br/>Spark MLlib]
    end

    subgraph CONSUMO["Consumo"]
        R[Informe de calidad<br/>reports/]
        T[CSV para Tableau]
        D[Dashboard Tableau]
        P[Memoria y presentación]
    end

    A1 --> B
    A2 --> B
    A3 -. referencia semántica .-> Q
    B --> Q --> S --> G
    Q --> R
    G --> M
    G --> T
    M --> T
    T --> D --> P
    R --> P
```

## 2.2 Capas de datos

| Capa | Qué contiene | Transformaciones | Formato | Notebook |
|---|---|---|---|---|
| **Raw** | Ficheros originales de FinPlus | Ninguna | CSV | (entrada) |
| **Bronze** | Copia fiel de los CSV | Lectura con esquema explícito, control de filas corruptas, columnas de trazabilidad (`_source_file`, `_ingest_ts`) | Parquet | `01_ingesta_bronze` |
| **Silver** | Datos limpios y tipados | Tipos, fechas, nombres, normalización de categorías, marcas `FLAG_*` e indicadores `HAS_*`. No se eliminan filas ni se imputan numéricos | Parquet (BEHAVIOURAL particionado por `YEAR`) | `02_calidad_silver` |
| **Gold** | Tabla analítica: 1 fila por cliente | Agregación de BEHAVIOURAL por cliente (20 indicadores), variables derivadas, `left join` con CLIENTS | Parquet + CSV para Tableau | `03_integracion_gold` |
| **Modelado** | Predicciones y métricas | Imputación y escalado dentro del pipeline de ML (solo con datos de entrenamiento), entrenamiento y evaluación | Parquet / CSV | `05` y `06` (ML) |

**Por qué por capas:** cada capa se puede volver a generar desde la anterior, así que un error en la limpieza no obliga a repetir la ingesta. Además, bronze conserva siempre el dato original para auditar cualquier decisión, que es lo que exige el enunciado al pedir que las incidencias se documenten sin corregirlas por nuestra cuenta.

## 2.3 Tecnologías elegidas y justificación

| Necesidad | Tecnología | Por qué | Alternativa descartada |
|---|---|---|---|
| Procesamiento | **Apache Spark (PySpark 3.5.3)** | Requisito del enunciado. Procesamiento distribuido en memoria y API de DataFrames; el mismo código funciona en un portátil o en un clúster | Pandas: más sencillo con este volumen, pero no escala ni cumple el requisito |
| Almacenamiento intermedio | **Parquet** | Formato columnar y comprimido: lee solo las columnas necesarias, conserva tipos y ocupa mucho menos que el CSV. El particionado por año permite leer solo los años consultados (*partition pruning*) | CSV: sin tipos y lento. Base de datos relacional: rígida y sin ventaja para un proceso batch (CT7) |
| Entorno | **Docker + docker-compose** con imagen fijada (`quay.io/jupyter/pyspark-notebook:spark-3.5.3`) | Los tres miembros ejecutan exactamente el mismo Spark, Java y Python. Elimina el "en mi ordenador funciona" | Instalación local: versiones distintas de Java y Spark en cada portátil |
| Desarrollo | **Jupyter Lab** | Combina código, resultados y explicaciones: sirve como evidencia ejecutada | Scripts sueltos: menos legibles para el comité |
| Machine Learning | **Spark MLlib** | Se integra con los DataFrames de Spark y mantiene todo el flujo en la misma tecnología | scikit-learn: válido, pero obliga a pasar los datos a pandas |
| Control de versiones | **Git + GitHub (repositorio privado)** | Historial, trabajo en paralelo y evidencia de colaboración | Carpetas compartidas: sin historial ni trazabilidad |
| Visualización | **Tableau** | Dashboards interactivos con filtros sin programar, orientados a directivos | Gráficos en notebooks: no son interactivos ni ejecutivos |

## 2.4 Compromisos de diseño

- **Un solo nodo frente a un clúster.** El volumen total es de unos 210 MB y 1,9 millones de filas, que caben en la memoria de un portátil. Un clúster (Hadoop/YARN, Databricks o EMR) añadiría coste y complejidad sin mejorar el rendimiento. Usamos Spark en modo local porque el código es **el mismo** que en un clúster: si FinPlus multiplicara el volumen por mil, bastaría con cambiar dónde se ejecuta, no cómo está escrito.
- **Batch frente a streaming.** Se descartan las arquitecturas Lambda y Kappa (CT3) porque los datos llegan como extracciones estáticas y el caso de uso (priorizar revisiones de riesgo) no requiere respuesta en tiempo real. Una actualización periódica (por ejemplo, mensual) es suficiente.
- **Sobrecoste de Spark con pocos datos.** Con este volumen, Spark tarda más en arrancar que pandas en procesar. Lo aceptamos a cambio de escalabilidad y de cumplir el requisito técnico.
- **`toPandas()` solo al final.** Únicamente se pasa a pandas lo que ya está agregado (para gráficos y exportación a Tableau), nunca los 1,7 millones de registros.
- **Datos fuera de Git.** Los CSV no se suben al repositorio: GitHub limita los archivos a 100 MB y son datos de un cliente. Cada miembro los copia en `data/raw/`.

## 2.5 Cómo escalaría en producción (propuesta futura, no implementada)

| Componente actual | Equivalente en producción |
|---|---|
| Carpeta `data/` local | Almacenamiento de objetos en la nube (S3, ADLS o GCS) o HDFS |
| Spark en modo local | Clúster gestionado (Databricks, EMR o Dataproc) |
| Ejecución manual de notebooks | Orquestador (Apache Airflow) con ejecución mensual |
| Parquet | Delta Lake o Apache Iceberg (transacciones ACID e historial de versiones) |
| CSV para Tableau | Conexión directa de Tableau a un almacén de datos |

## 2.6 Organización del equipo

| Persona | Rol | Responsabilidades |
|---|---|---|
| **Andrea Belaunzaran** | Ingeniera de datos y responsable del repositorio | Entorno Docker, pipeline ETL (bronze, silver y gold), informe de calidad, arquitectura, README y reproducibilidad |
| **Iñigo Erce** | Analista de negocio y visualización | KPIs, análisis exploratorio y dashboard en Tableau |
| **Anastasia Laguera** | Científica de datos | Diseño del experimento, baselines, modelos, validación, interpretación y limitaciones del ML |
| **Los tres** | | Planteamiento de negocio, memoria técnica, presentación y revisión cruzada |

## 2.7 Planificación

| Fecha | Hito | Checkpoint |
|---|---|---|
| 9 dic | Entorno Docker, repositorio y planteamiento de negocio | CP1, CP3 |
| 10-11 dic | Ingesta bronze, controles de calidad y capa silver | CP4 |
| 11-14 dic | Capa gold, KPIs, EDA y baselines de ML | CP4, CP5 |
| 14-16 dic | Arquitectura, experimentos de ML | CP2, CP5 |
| 15 dic | Revisión intermedia con FinPlus Assistant | |
| 16-17 dic | Dashboard, interpretación del modelo, README | CP6, CP7 |
| 18 dic | Memoria técnica | CP7 |
| 19 dic | Presentación, ensayo y prueba de reproducción desde cero | CP7 |
| 20 dic, 12:00 | Entrega final | |

## 2.8 Flujo de colaboración

1. Rama principal `main`; cada miembro trabaja en **sus propios notebooks** para evitar conflictos (Git no combina bien los `.ipynb`).
2. Antes de trabajar: *Fetch* y *Pull*. Al terminar: *Commit* con un mensaje descriptivo (por ejemplo, `A2: controles de calidad`) y *Push*.
3. Los notebooks se suben **ejecutados**, con las salidas visibles como evidencia.
4. Reunión diaria de 15 minutos para coordinar dependencias (por ejemplo, avisar cuando la capa gold está lista para EDA y ML).
5. Revisión cruzada: cada bloque lo revisa al menos otro miembro antes de la entrega.
