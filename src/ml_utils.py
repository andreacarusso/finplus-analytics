"""Funciones compartidas de Machine Learning (Anastasia).

Los notebooks 05 y 06 las importan para no repetir código:
    import sys; sys.path.append("/home/jovyan/work/src")
    import ml_utils as U
"""
import os
import numpy as np
import pandas as pd
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.classification import LogisticRegression, GBTClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.feature import (Imputer, StringIndexer, OneHotEncoder,
                                VectorAssembler, StandardScaler)
from pyspark.ml.functions import vector_to_array
from pyspark.ml.tuning import CrossValidator, ParamGridBuilder
from sklearn.metrics import roc_auc_score, average_precision_score

# ------------------------------------------------------------------ rutas
BASE = os.environ.get("FINPLUS_BASE", "/home/jovyan/work")
GOLD_PATH = "/home/jovyan/work/data/processed/gold/clientes_gold"
SPLIT_PATH = f"{BASE}/data/processed/ml/train_ids.parquet"
REPORTS = f"{BASE}/reports"
TABLEAU = f"{BASE}/data/processed/tableau"

# ------------------------------------------------------------ constantes
ID = "CLIENT_ID"
LABEL = "NON_COMPLIANT_CONTRACT"
BASELINE_SCORE = "PROACTIVE_SCORING"      # scoring actual de FinPlus
LEAK_COLS = ["BEHAVIORAL_SCORING", "HAS_BEHAVIORAL_SCORING"]  # posible fuga (INC-16)
SEED = 42
METRICS = ["pr_auc", "roc_auc", "recall_top10"]
FAST = bool(os.environ.get("FINPLUS_FAST"))   # solo para pruebas rápidas del código
NUM_TYPES = ("int", "bigint", "double", "float", "smallint", "tinyint")


# ------------------------------------------------------------------ datos
def load_gold(spark):
    """Lee la tabla gold, descarta filas sin etiqueta y deja los numéricos en double."""
    df = spark.read.parquet(GOLD_PATH).filter(F.col(LABEL).isNotNull())
    for c, t in df.dtypes:
        if c == ID or c.startswith("_"):
            continue
        if c == LABEL or t == "boolean" or t.startswith("decimal") or t in NUM_TYPES:
            df = df.withColumn(c, F.col(c).cast("double"))
    return df


def get_split(spark, df, frac=0.8):
    """Partición 80/20 estratificada. Se guarda la lista de CLIENT_ID de train
    para que los notebooks 05 y 06 usen exactamente la misma partición."""
    if not os.path.exists(SPLIT_PATH):
        os.makedirs(os.path.dirname(SPLIT_PATH), exist_ok=True)
        tr = df.sampleBy(LABEL, fractions={0.0: frac, 1.0: frac}, seed=SEED)
        tr.select(ID).write.mode("overwrite").parquet(SPLIT_PATH)
    ids = spark.read.parquet(SPLIT_PATH)
    train = df.join(ids, ID, "left_semi").cache()
    test = df.join(ids, ID, "left_anti").cache()
    return train, test


def find_col(df, include, exclude=()):
    """Busca columnas por palabra clave en el nombre (para sexo, edad...)."""
    return [c for c in df.columns
            if any(k in c.upper() for k in include)
            and not any(k in c.upper() for k in exclude)]


def age_groups(s):
    if pd.api.types.is_numeric_dtype(s):
        return pd.cut(s, [0, 30, 40, 50, 60, 200],
                      labels=["<=30", "31-40", "41-50", "51-60", ">60"]).astype(str)
    return s.astype(str)


# ------------------------------------------------------------- variables
def split_columns(df, exclude=(), max_cat=30):
    """Separa columnas numéricas y categóricas (texto con pocas categorías)."""
    num, cat = [], []
    for c, t in df.dtypes:
        if c in exclude or c in (ID, LABEL) or c.startswith("_"):
            continue
        if t == "double":
            num.append(c)
        elif t == "string":
            cat.append(c)
    if cat:
        row = df.agg(*[F.approx_count_distinct(c).alias(c) for c in cat]).first()
        cat = [c for c in cat if row[c] <= max_cat]
    return num, cat


def feature_sets(df, exclude=()):
    """Cuatro conjuntos de variables: base, +tarjeta, +BEHAVIORAL_SCORING, ambas."""
    num, cat = split_columns(df, exclude=exclude)
    card = [c for c in df.columns if c.startswith("CARD_") or c == "HAS_CARD_DATA"]

    def sel(drop):
        return ([c for c in num if c not in drop], [c for c in cat if c not in drop])

    sets = {"base": sel(card + LEAK_COLS), "card": sel(LEAK_COLS),
            "bs": sel(card), "card_bs": sel([])}
    return sets, card


def fit_clip(train, num, lo=0.01, hi=0.99):
    """Límites p1-p99 calculados solo con train (los ratios tienen valores extremos)."""
    qs = train.approxQuantile(num, [lo, hi], 0.001)
    return {c: tuple(q) for c, q in zip(num, qs) if len(q) == 2 and q[0] < q[1]}


def apply_clip(df, bounds):
    cols = []
    for c in df.columns:
        if c in bounds:
            a, b = bounds[c]
            x = F.col(c)
            cols.append(F.when(x.isNull(), F.lit(None).cast("double"))
                         .otherwise(F.least(F.greatest(x, F.lit(a)), F.lit(b))).alias(c))
        else:
            cols.append(F.col(c))
    return df.select(*cols)


# --------------------------------------------------------------- modelos
def build_pipeline(num, cat, estimator, scale):
    """Imputación (mediana) -> one-hot -> ensamblado -> [escalado] -> modelo.
    Todo se ajusta solo con los datos de entrenamiento (sin fuga)."""
    imp = [c + "_imp" for c in num]
    stages = [Imputer(inputCols=num, outputCols=imp, strategy="median")]
    ohe_cols = []
    if cat:
        stages += [StringIndexer(inputCol=c, outputCol=c + "_idx", handleInvalid="keep") for c in cat]
        ohe_cols = [c + "_ohe" for c in cat]
        stages.append(OneHotEncoder(inputCols=[c + "_idx" for c in cat],
                                    outputCols=ohe_cols, handleInvalid="keep"))
    if scale:
        stages.append(VectorAssembler(inputCols=imp + ohe_cols, outputCol="features_raw", handleInvalid="keep"))
        stages.append(StandardScaler(inputCol="features_raw", outputCol="features", withMean=False))
    else:
        stages.append(VectorAssembler(inputCols=imp + ohe_cols, outputCol="features", handleInvalid="keep"))
    stages.append(estimator)
    return Pipeline(stages=stages)


def run_cv(train, num, cat, kind, folds=3):
    """Validación cruzada en train. kind = 'LR' o 'GBT'. Métrica de selección: PR-AUC."""
    if kind == "LR":
        est = LogisticRegression(featuresCol="features", labelCol=LABEL, maxIter=100)
        grid = ParamGridBuilder().addGrid(est.regParam, [0.01] if FAST else [0.001, 0.01, 0.1]).build()
        scale = True
    else:
        est = GBTClassifier(featuresCol="features", labelCol=LABEL, maxIter=3 if FAST else 40, seed=SEED)
        grid = ParamGridBuilder().addGrid(est.maxDepth, [3] if FAST else [3, 5]).build()
        scale = False
    cv = CrossValidator(estimator=build_pipeline(num, cat, est, scale),
                        estimatorParamMaps=grid,
                        evaluator=BinaryClassificationEvaluator(labelCol=LABEL, metricName="areaUnderPR"),
                        numFolds=2 if FAST else folds, seed=SEED, parallelism=2)
    m = cv.fit(train)
    i = int(np.argmax(m.avgMetrics))
    best = {p.name: v for p, v in grid[i].items()}
    return m.bestModel, float(m.avgMetrics[i]), best


def predict(model, df):
    """Probabilidad de incumplimiento por cliente, ordenada por CLIENT_ID."""
    return (model.transform(df)
            .select(ID, LABEL, vector_to_array("probability")[1].alias("score"))
            .orderBy(ID).toPandas())


def feature_names(model, df):
    sch = model.transform(df).schema
    col = "features_raw" if "features_raw" in sch.names else "features"
    attrs = sch[col].metadata["ml_attr"]["attrs"]
    flat = sorted([a for g in attrs.values() for a in g], key=lambda a: a["idx"])
    return [a["name"] for a in flat]


def baseline_scores(train, test):
    """B1: clasificador trivial (tasa media). B2: PROACTIVE_SCORING como puntuación."""
    tr = train.select(BASELINE_SCORE, LABEL).toPandas()
    med = tr[BASELINE_SCORE].median()
    sign = 1 if roc_auc_score(tr[LABEL], tr[BASELINE_SCORE].fillna(med)) >= 0.5 else -1
    te = test.select(ID, LABEL, BASELINE_SCORE).orderBy(ID).toPandas()
    y = te[LABEL].values
    scores = {"B1_trivial": np.full(len(y), tr[LABEL].mean()),
              "B2_proactive_scoring": sign * te[BASELINE_SCORE].fillna(med).values}
    return te[ID].values, y, scores, sign


# --------------------------------------------------------------- métricas
def _order(s):
    """Orden de mayor a menor riesgo; los empates se desempatan al azar (semilla fija)."""
    tie = np.random.default_rng(0).random(len(s))
    return np.lexsort((tie, -s))


def recall_at(y, s, frac=0.10):
    k = int(np.ceil(frac * len(y)))
    return y[_order(s)[:k]].sum() / y.sum()


def metrics(y, s):
    return {"pr_auc": average_precision_score(y, s),
            "roc_auc": roc_auc_score(y, s),
            "recall_top10": recall_at(y, s)}


def bootstrap(y, scores, ref, n_boot=500, seed=SEED):
    """IC 95 % por bootstrap sobre test. También la diferencia frente al modelo `ref`
    (mismas remuestras, por eso es una comparación pareada)."""
    rng = np.random.default_rng(seed)
    n = len(y)
    val = {m: {k: [] for k in METRICS} for m in scores}
    dif = {m: {k: [] for k in METRICS} for m in scores if m != ref}
    for _ in range(n_boot):
        i = rng.integers(0, n, n)
        yb = y[i]
        if yb.sum() == 0:
            continue
        mb = {m: metrics(yb, s[i]) for m, s in scores.items()}
        for m in scores:
            for k in METRICS:
                val[m][k].append(mb[m][k])
                if m != ref:
                    dif[m][k].append(mb[m][k] - mb[ref][k])
    rows = []
    for m, s in scores.items():
        point = metrics(y, s)
        r = {"modelo": m}
        for k in METRICS:
            lo, hi = np.percentile(val[m][k], [2.5, 97.5])
            r.update({k: point[k], k + "_lo": lo, k + "_hi": hi})
            if m != ref:
                dlo, dhi = np.percentile(dif[m][k], [2.5, 97.5])
                r.update({f"d_{k}": point[k] - metrics(y, scores[ref])[k],
                          f"d_{k}_lo": dlo, f"d_{k}_hi": dhi})
        rows.append(r)
    return pd.DataFrame(rows)


def capture_curve(y, s):
    """% de incumplidores encontrados al revisar el x % de clientes con más riesgo."""
    o = _order(s)
    cum = np.cumsum(y[o]) / y.sum()
    pct = np.arange(1, 101)
    idx = np.ceil(pct / 100 * len(y)).astype(int) - 1
    return pd.DataFrame({"pct_revisado": pct, "pct_capturado": cum[idx] * 100})


def threshold_table(y, s, pcts=(0.05, 0.10, 0.15, 0.20, 0.30)):
    o = _order(s)
    rows = []
    for p in pcts:
        k = int(np.ceil(p * len(y)))
        top = o[:k]
        rows.append({"clientes_revisados_%": int(p * 100), "n_revisados": k,
                     "incumplidores_capturados_%": round(100 * y[top].sum() / y.sum(), 1),
                     "precision_%": round(100 * y[top].mean(), 1),
                     "lift": round(y[top].mean() / y.mean(), 2),
                     "umbral_prob": round(float(s[top].min()), 4)})
    return pd.DataFrame(rows)


def group_report(df, group_col, top=0.10):
    """Sesgos: con un umbral único (top 10 % global), ¿a quién marca el modelo?"""
    thr = np.sort(df["score"].values)[::-1][int(np.ceil(top * len(df))) - 1]
    d = df.assign(marcado=df["score"] >= thr)
    rows = []
    for g, x in d.groupby(group_col):
        r = {group_col: g, "n": len(x), "tasa_incumplimiento_%": round(100 * x["y"].mean(), 2),
             "marcados_%": round(100 * x["marcado"].mean(), 2),
             "incumplidores_detectados_%": round(100 * x.loc[x["y"] == 1, "marcado"].mean(), 1)
             if x["y"].sum() > 0 else np.nan}
        r["roc_auc"] = round(roc_auc_score(x["y"], x["score"]), 3) if 0 < x["y"].sum() < len(x) else np.nan
        rows.append(r)
    return pd.DataFrame(rows)
