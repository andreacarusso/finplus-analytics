"""
Ejecuta el pipeline completo de FinPlus de principio a fin, notebook a notebook.

Uso (con el contenedor en marcha, desde la carpeta del proyecto):
    docker compose exec pyspark python /home/jovyan/work/src/run_pipeline.py

Cada notebook se ejecuta con nbconvert y se guarda con sus salidas
(--inplace), de modo que el repositorio queda con evidencias ejecutadas.
Si un notebook falla, el script se detiene e indica cuál.
"""
import glob
import os
import subprocess
import sys
import time
from pathlib import Path

NOTEBOOKS = Path("/home/jovyan/work/notebooks")

# Orden de ejecución. Añadid aquí los notebooks nuevos (EDA, ML, exportación).
ETAPAS = [
    "01_ingesta_bronze.ipynb",
    "02_calidad_silver.ipynb",
    "03_integracion_gold.ipynb",
    # "04_eda_kpis.ipynb",
    # "05_ml_baselines.ipynb",
    # "06_ml_experimentos.ipynb",
]


def entorno_spark() -> dict:
    """Añade PySpark al PYTHONPATH. Jupyter lo hace al arrancar el contenedor,
    pero un proceso lanzado con `docker compose exec` no hereda esa configuración."""
    env = os.environ.copy()
    spark_home = env.get("SPARK_HOME", "/usr/local/spark")
    rutas = [f"{spark_home}/python"] + glob.glob(f"{spark_home}/python/lib/py4j-*-src.zip")
    if env.get("PYTHONPATH"):
        rutas.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(rutas)
    return env


def ejecutar(notebook: str) -> float:
    ruta = NOTEBOOKS / notebook
    if not ruta.exists():
        sys.exit(f"ERROR: no existe {ruta}")
    inicio = time.time()
    resultado = subprocess.run(
        ["jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
         "--ExecutePreprocessor.timeout=-1", str(ruta)],
        capture_output=True, text=True, env=entorno_spark(),
    )
    if resultado.returncode != 0:
        print(resultado.stderr[-3000:])
        sys.exit(f"ERROR: ha fallado {notebook}. Revisa el mensaje de arriba.")
    return time.time() - inicio


if __name__ == "__main__":
    total = time.time()
    for nb in ETAPAS:
        print(f"▶ Ejecutando {nb} ...", flush=True)
        segundos = ejecutar(nb)
        print(f"  ✔ {nb} terminado en {segundos:.0f} s", flush=True)
    print(f"\nPipeline completo en {(time.time() - total) / 60:.1f} minutos.")
