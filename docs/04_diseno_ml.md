# Diseño del experimento de Machine Learning (M1)

· Checkpoint CP5 · Notebooks: `05_ml_baselines.ipynb`, `06_ml_experimentos.ipynb` · Código común: `src/ml_utils.py`

## 1. Formulación

| Elemento | Decisión | Justificación |
|---|---|---|
| Problema | Clasificación binaria | Es la única etiqueta documentada en el diccionario |
| Unidad de observación | Cliente (`CLIENT_ID`), 162.977 filas | Es la granularidad de la etiqueta; `CLIENT_ID` es único (control de calidad A2) |
| Etiqueta | `NON_COMPLIANT_CONTRACT` (1 = incumple) | Clase positiva ≈ 8 % (desbalanceo) |
| Uso previsto | **Ordenar clientes por riesgo para priorizar revisiones** | No se plantea conceder o denegar productos automáticamente |
| Tabla de entrada | `data/processed/gold/clientes_gold.parquet` | Una fila por cliente, 81 columnas |

## 2. Variables

**Se usan:** demografía, producto, ocupación, ingresos y ratios derivados (carga financiera, crédito/ingresos, cuota/crédito), antigüedades, historial de solicitudes (tasas de aprobación y denegación), `PROACTIVE_SCORING`, `REACTIVE_SCORING` y marcas `FLAG_*`. Categóricas con ≤ 30 categorías (one-hot); el resto de texto se descarta.

**No se usan, y por qué:**

| Variable | Motivo |
|---|---|
| `CLIENT_ID`, columnas `_ingest_ts`, `_source_file` | Identificador y trazabilidad; no tienen contenido predictivo legítimo |
| Sexo | Variable sensible. No entra en el modelo; solo se usa para auditar sesgos |
| `BEHAVIORAL_SCORING`, `HAS_BEHAVIORAL_SCORING` | El diccionario lo define como análisis *a posteriori*: posible fuga (INC-16). Se evalúa **con y sin** ella y el modelo recomendado no la usa |
| Variables de tarjeta (`CARD_*`, `HAS_CARD_DATA`) | Solo cubren al 28,3 % de clientes y se calculan sobre todo el historial sin fecha de referencia (INC-23, INC-24). Se evalúan **con y sin** ellas |

**Disponibilidad temporal.** CLIENTS no tiene fecha del contrato ni de la etiqueta (INC-24), por lo que **no se puede garantizar que ninguna variable sea anterior al incumplimiento**. Es una limitación del dato, no del modelo; se declara y se mitiga con los experimentos con/sin variables sospechosas.

## 3. Baselines

| Baseline | Qué es | Para qué sirve |
|---|---|---|
| B1 · trivial | Predice a todos la tasa media | Suelo: PR-AUC = tasa de incumplimiento, ROC-AUC = 0,5 |
| B2 · `PROACTIVE_SCORING` | Scoring actual de FinPlus como puntuación de riesgo (el sentido, alto = más o menos riesgo, se decide con train) | Responde a la pregunta de negocio: ¿mejoramos lo que FinPlus ya tiene? |

## 4. Métricas

- **PR-AUC (métrica principal):** con solo un 8 % de positivos, mide mejor la calidad del ranking que ROC-AUC.
- **ROC-AUC:** capacidad general de ordenar; se reporta por comparabilidad.
- **Recall en el 10 % de mayor riesgo** (% de incumplidores encontrados revisando al 10 % de clientes): traduce el modelo a capacidad de revisión real; es el KPI 6 del dashboard.
- **No se usa accuracy:** un modelo que dijera "nadie incumple" acertaría el 92 % y no serviría para nada.
- **Incertidumbre:** intervalos al 95 % por bootstrap (500 remuestras) sobre test, y para la **diferencia** frente a B2 con las mismas remuestras (comparación pareada).

## 5. Validación

1. Partición 80/20 **estratificada** por etiqueta, semilla 42, guardada en disco para que todos los notebooks usen la misma.
2. Validación cruzada de 3 pliegues **solo en train** para elegir hiperparámetros (métrica: PR-AUC).
3. Test se usa **una sola vez**, para informar.
4. Imputación (mediana), recorte de extremos (percentiles 1-99), codificación y escalado se **ajustan solo con train** (dentro del pipeline, o con límites calculados en train).
5. No es posible validación temporal por falta de fechas (INC-24); se declara.

## 6. Modelos y experimentos

| Modelo | Por qué |
|---|---|
| Regresión logística (L2) | Modelo lineal interpretable, referencia estándar en riesgo de crédito; sus coeficientes se pueden explicar a negocio |
| Gradient Boosted Trees (Spark MLlib) | Captura no linealidades e interacciones en datos tabulares sin mucho preprocesado |

Ambas elecciones se contrastaron con MLpedia (https://jorge-fresco-ai.github.io/mlpedia/): la ficha «Regresión Logística» (familia Lineales) la recomienda como baseline fuerte, interpretable y probabilístico con regularización integrada, y la ficha «Gradient Boosting Classifier» (familia Boosting) la recomienda para clasificación tabular con relaciones complejas, con validación cruzada para controlar el sobreajuste. En Spark se usa su equivalente, GBTClassifier.

Cuadrícula: 2 modelos × 4 conjuntos de variables = 8 experimentos.

| Conjunto | Contiene |
|---|---|
| `base` | Sin tarjeta y sin `BEHAVIORAL_SCORING` |
| `card` | `base` + variables de tarjeta |
| `bs` | `base` + `BEHAVIORAL_SCORING` |
| `card_bs` | Todo |

## 7. Hipótesis y regla de decisión

- **H5:** un modelo multivariable mejora el ranking frente a `PROACTIVE_SCORING`. Se acepta si el intervalo bootstrap al 95 % de la diferencia de PR-AUC frente a B2 **excluye el 0**; si no, se documenta que no se puede afirmar.
- **H6:** `BEHAVIORAL_SCORING` aporta información posterior al hecho. Se considera compatible con fuga si añadirla mejora mucho el rendimiento; al no haber fechas no puede confirmarse, así que se excluye del modelo recomendado.
- **Modelo final:** el de mayor PR-AUC en validación cruzada (no en test) entre los conjuntos sin `BEHAVIORAL_SCORING`.

## 8. Riesgos de fuga y mitigaciones

| Riesgo | Mitigación |
|---|---|
| `BEHAVIORAL_SCORING` posterior al incumplimiento | Experimento con/sin y exclusión del modelo recomendado |
| Variables de tarjeta calculadas con todo el historial | Experimento con/sin y aviso de cobertura del 28 % |
| Estadísticos de imputación/escalado calculados con test | Ajuste solo con train |
| Elegir modelo mirando test | Selección por validación cruzada |
| Mismo cliente en train y test | `CLIENT_ID` único: no ocurre |

## 9. Interpretación, sesgos y límites previstos

Coeficientes e importancias con comprobación de sentido de negocio; auditoría por sexo y tramo de edad con un umbral único (top 10 %); umbral elegido por capacidad de revisión; limitaciones documentadas (asociación, no causalidad; sin validación temporal; cobertura de tarjeta).
