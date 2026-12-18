# Texto de la memoria técnica: partes de Anastasia

> Cómo usarlo: ejecuta los notebooks 05 y 06, sustituye cada **[X]** con tus números (el notebook 06 imprime una tabla lista para pegar en la sección 10 "Resumen listo para la memoria") y pega cada bloque en su sección de la memoria. Todo lo que no lleva [X] ya es definitivo.

---

## BLOQUE 1 · Sección «Machine Learning» (sustituye el texto pendiente)

### Formulación
El problema se formula como una clasificación binaria a nivel de cliente: dado un cliente, estimar la probabilidad de que incumpla las condiciones de su contrato (`NON_COMPLIANT_CONTRACT`, clase positiva ≈ 8 %). El modelo no decide conceder o denegar productos: ordena a los clientes por riesgo para que FinPlus concentre las revisiones donde más falta hacen. El diseño completo está en `docs/04_diseno_ml.md`.

Se usan demografía, producto, ocupación, ingresos, ratios derivados, historial de solicitudes y los scorings `PROACTIVE_SCORING` y `REACTIVE_SCORING`. Se excluyen el identificador, el sexo (variable sensible, solo se usa para auditar sesgos) y `BEHAVIORAL_SCORING`, que el diccionario describe como un análisis a posteriori y podría contener información posterior al incumplimiento. Las variables de tarjeta, que cubren solo al 28,3 % de los clientes, se evalúan con y sin ellas.

### Baselines
Se establecen dos referencias. B1 es un clasificador trivial que asigna a todos la tasa media, y sirve de suelo. B2 usa `PROACTIVE_SCORING` directamente como puntuación de riesgo, y responde a la pregunta de negocio: ¿mejoramos lo que FinPlus ya tiene? Con los datos de entrenamiento se determinó que [un valor mayor / menor] del scoring indica [más / menos] riesgo.

### Métricas
Con una clase positiva de solo el 8 %, la accuracy no es informativa: un modelo que predijera que nadie incumple acertaría cerca del 92 %. Se usan PR-AUC (métrica principal), ROC-AUC y el recall en el 10 % de clientes de mayor riesgo, que indica qué porcentaje de los incumplidores se encuentra revisando a ese 10 %. Todas se acompañan de intervalos de confianza al 95 % por bootstrap (500 remuestras) sobre el conjunto de test; la diferencia frente a B2 se calcula con las mismas remuestras.

### Estrategia de validación
Se hizo una partición 80/20 estratificada por la etiqueta con semilla fija (42): [N train] clientes para entrenamiento y [N test] para test, con una tasa de incumplimiento de [X] % y [X] % respectivamente. Los hiperparámetros se eligieron con validación cruzada de 3 pliegues dentro de train (métrica PR-AUC), y el conjunto de test solo se usó para informar. La imputación por la mediana, el recorte de valores extremos (percentiles 1 y 99), la codificación y el escalado se ajustaron únicamente con los datos de entrenamiento. No se pudo hacer una validación temporal porque CLIENTS no incluye fechas de contrato ni de incumplimiento (INC-24).

### Modelos y experimentos
Se compararon una regresión logística con regularización L2 (modelo lineal interpretable, estándar en riesgo de crédito) y Gradient Boosted Trees de Spark MLlib (captura no linealidades e interacciones), con cuatro conjuntos de variables: base, base más tarjeta, base más `BEHAVIORAL_SCORING` y todas.

**Tabla 1. Resultados en test (IC 95 % bootstrap).**
*(Pegar aquí la tabla del notebook 06, sección 10.)*

**Figura 2.** Curva de captura (`reports/figuras/curva_captura.png`). Pie sugerido: «Revisando al 10 % de clientes con más riesgo, el modelo encuentra el [X] % de los incumplidores frente al [X] % del scoring actual y al 10 % al azar.»

### Resultado frente al scoring actual (H5)
El modelo final es [LR/GBT] con el conjunto [base/card] (seleccionado por validación cruzada). Obtiene una PR-AUC de [X] [IC], frente a [X] [IC] del scoring actual; la diferencia es de [+X] [IC]. [Como el intervalo excluye el 0, se acepta H5. / Como el intervalo incluye el 0, no puede afirmarse que el modelo mejore al scoring actual con estos datos, y así se documenta.]

### Análisis de fuga (H6)
Añadir `BEHAVIORAL_SCORING` cambia la PR-AUC de [X] a [X] en regresión logística y de [X] a [X] en GBT. [Esta mejora tan grande es compatible con información posterior al incumplimiento (o con una variable muy informativa), y sin fechas no puede distinguirse.] Por prudencia, el modelo recomendado **no** la utiliza. Añadir las variables de tarjeta cambia la PR-AUC en [+X], por lo que [aportan / no aportan] valor apreciable, y solo están disponibles para el 28,3 % de clientes.

### Interpretación
*(Figura 3: `reports/figuras/importancia_variables.png`.)* Las variables con más peso son [1], [2] y [3]. [Su signo tiene sentido de negocio: por ejemplo, una mayor carga financiera se asocia con más riesgo (H1).] [Indicar cualquier variable sospechosa de ser proxy del resultado.] Son asociaciones, no relaciones causales.

### Sesgos
Con un umbral único (el 10 % de mayor riesgo), el modelo marca al [X] % de los hombres y al [X] % de las mujeres, cuando sus tasas reales de incumplimiento son [X] % y [X] %; detecta al [X] % y al [X] % de sus incumplidores. Por tramos de edad, [describir el grupo con mayor diferencia entre `marcados_%` y `tasa_incumplimiento_%`]. [Conclusión: no se observan / se observan diferencias relevantes en …]

### Elección del umbral
**Tabla 2. Captura según capacidad de revisión.** *(Pegar tabla de umbrales del notebook.)* Si FinPlus puede revisar al [X] % de clientes, se encuentra el [X] % de los incumplidores (lift de [X] sobre el azar). El umbral debe fijarse por capacidad de revisión, no por una probabilidad de corte, porque el modelo sirve para ordenar y no está calibrado para decidir.

---

## BLOQUE 2 · Limitaciones propias del modelo (añadir a «Limitaciones»)

- No se pudo realizar validación temporal ni descartar por completo la fuga de información: no hay fechas de contrato ni de incumplimiento.
- `BEHAVIORAL_SCORING` queda fuera del modelo recomendado por posible fuga; si FinPlus confirma que se calcula antes del evento, podría incorporarse.
- Las variables de tarjeta cubren solo al 28,3 % de los clientes, que además tienen una tasa de incumplimiento distinta (8,72 % frente a 7,88 %), por lo que los resultados con tarjeta no se pueden extrapolar a toda la cartera.
- Los intervalos de confianza reflejan solo la variabilidad del conjunto de test; no incluyen la incertidumbre por cambios futuros en la cartera.
- El modelo no está calibrado ni validado para decisiones automáticas de concesión: su uso es priorizar revisiones.
- Se detectan asociaciones, no causas. [Añadir cualquier limitación de sesgo observada.]

---

## BLOQUE 3 · Tabla «Resultados demostrados / propuestas futuras» (filas de Anastasia)

| Demostrado (evidencia en el repositorio) | Propuesta futura (no implementada) |
|---|---|
| Dos baselines y [8] experimentos evaluados con IC bootstrap (`reports/metricas_ml.csv`) | Validación temporal cuando FinPlus entregue fechas |
| Análisis de fuga con y sin `BEHAVIORAL_SCORING` y con y sin variables de tarjeta | Confirmar con FinPlus el momento de cálculo de `BEHAVIORAL_SCORING` |
| Auditoría de sesgos por sexo y edad y tabla de umbrales por capacidad de revisión | Calibración de probabilidades y monitorización del modelo en producción |

---

## BLOQUE 4 · Anexo A, fila CP5

| CP5. Machine Learning | `docs/04_diseno_ml.md`, `notebooks/05_ml_baselines.ipynb`, `notebooks/06_ml_experimentos.ipynb`, `src/ml_utils.py`, `reports/metricas_ml.csv` | 10-17 dic |

## BLOQUE 5 · Anexo B (tu parte)
Indica qué IA has usado y para qué (por ejemplo: «Claude, para generar el esqueleto del código de los notebooks 05 y 06 y los borradores de los textos; los resultados, la interpretación y las decisiones los ha revisado y validado Anastasia») y resume las revisiones con FinPlus Assistant del 15 y el 19 de diciembre, con las actas en `docs/actas/`.

---

## BLOQUE 6 · Presentación (tus 3,5 minutos)

**Modelo (2,5 min)**
1. *(20 s)* «Predecimos el incumplimiento a nivel de cliente, para ordenar por riesgo y priorizar revisiones; no para conceder o denegar.»
2. *(30 s)* «Solo un 8 % incumple, así que la accuracy no vale: usamos PR-AUC, ROC-AUC y cuántos incumplidores encontramos revisando al 10 % de clientes.»
3. *(30 s)* «Comparamos con dos referencias: el azar y el scoring actual de FinPlus, `PROACTIVE_SCORING`.»
4. *(40 s)* Resultado: «Nuestro modelo encuentra el [X] % de los incumplidores revisando al 10 %, frente al [X] % del scoring actual. [La mejora es / no es] estadísticamente distinguible: el intervalo es […].»
5. *(30 s)* Fuga: «`BEHAVIORAL_SCORING` sube la PR-AUC de [X] a [X]: sospechamos que contiene información posterior al incumplimiento, así que no la usamos.»
6. *(10 s)* Interpretación: «Pesan sobre todo [1], [2] y [3], con sentido de negocio.»

**Limitaciones y recomendaciones (1 min)**
«No hay fechas, así que no podemos validar en el tiempo ni descartar del todo la fuga. Las tarjetas solo cubren al 28 % de clientes. Recomendamos que FinPlus nos dé las fechas del contrato y del incumplimiento y confirme cuándo se calcula `BEHAVIORAL_SCORING`, y que use el modelo para priorizar revisiones, con un umbral fijado por su capacidad de revisión.»

**Preguntas típicas**

| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué PySpark con este volumen? | Es un requisito del enunciado y el código escala sin cambios; con ~210 MB cabe en un portátil y aceptamos el sobrecoste de arranque. |
| ¿Cómo sabéis que no hay fuga? | No podemos garantizarlo sin fechas. Lo mitigamos: excluimos `BEHAVIORAL_SCORING`, comparamos con y sin tarjeta, ajustamos todo preprocesado solo con train y elegimos el modelo por validación cruzada, no por test. |
| ¿Por qué esa métrica? | Con un 8 % de positivos la accuracy engaña. PR-AUC mide el ranking; el recall en el top 10 % lo traduce a capacidad de revisión. |
| ¿Qué no se puede concluir? | Causalidad, rendimiento en el tiempo, resultados de tarjeta para el 72 % de clientes sin datos, y pérdida en euros. |
| ¿Mejora al scoring actual? | [Según el intervalo de la diferencia en PR-AUC: sí / no se puede afirmar.] |
| ¿Por qué no usar sexo? | Es sensible; lo excluimos y solo lo usamos para auditar si el modelo trata distinto a cada grupo. |
