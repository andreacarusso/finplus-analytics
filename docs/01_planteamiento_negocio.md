# 1. Planteamiento de negocio · FinPlus Analytics Challenge

**Equipo:** Iñigo Erce · Andrea Belaunzaran · Anastasia Laguera
**Asignatura:** Fundamentos de Big Data · Grado en Ciencia de Datos · Curso 2026-2027
**Checkpoint:** 1 · Planteamiento de negocio validable
**Versión:** 1.0 · 9 de diciembre de 2026

---

## 1.1 Contexto

FinPlus es una entidad financiera que comercializa dos productos de crédito (PRODUCT 1 y PRODUCT 2) y tarjetas de crédito. Dispone de dos fuentes de información sobre su cartera:

| Fuente | Contenido | Granularidad |
|---|---|---|
| `CLIENTS.csv` | Demografía, producto contratado, scorings internos e historial de solicitudes de préstamo | 1 fila por cliente |
| `BEHAVIOURAL.csv` | Saldos, límites, disposiciones y pagos mensuales de tarjetas de crédito | 1 fila por contrato de tarjeta y mes |
| `Data_Dictionary.xlsx` | Definición y codificación de los campos | Referencia semántica |

FinPlus quiere entender mejor su cartera, mejorar la calidad de su información y apoyar sus decisiones de riesgo con análisis descriptivo y aprendizaje automático.

## 1.2 Problema de negocio

Un cliente que **no cumple las condiciones de su contrato** genera pérdidas (impagos, costes de recobro y provisiones) y consume recursos de gestión. Hoy FinPlus utiliza tres scorings internos (reactivo, proactivo y de comportamiento), pero no sabe:

1. Qué perfil tienen los clientes que incumplen y en qué segmentos se concentran.
2. Si la información de la que dispone es fiable y completa.
3. Si es posible **ordenar a los clientes por riesgo de incumplimiento mejor que con su scoring actual**, para dirigir revisiones y acciones preventivas a quien más lo necesita.

## 1.3 Objetivos

| # | Objetivo | Cómo se mide |
|---|---|---|
| O1 | Construir un pipeline de datos reproducible en PySpark (ingesta, calidad, integración y persistencia) | El pipeline se ejecuta desde cero siguiendo el README y genera las capas bronze, silver y gold |
| O2 | Diagnosticar la calidad de los datos y documentar las incidencias entre diccionario y ficheros | Informe de calidad con cada incidencia, su impacto y el tratamiento aplicado |
| O3 | Caracterizar la cartera mediante KPIs bien definidos | Al menos 4 KPIs con fórmula, fuente y granularidad documentadas |
| O4 | Desarrollar un modelo supervisado que estime la probabilidad de incumplimiento (`NON_COMPLIANT_CONTRACT`) | Comparación frente a baselines con métricas adecuadas a clases desbalanceadas, sobre datos no vistos |
| O5 | Comunicar resultados e incertidumbre al comité | Dashboard en Tableau y presentación ejecutiva de 10 minutos |

## 1.4 Unidad de análisis y variable objetivo

- **Unidad de observación:** el cliente (`CLIENT_ID`). Los datos de tarjeta se agregarán a nivel cliente antes de integrarse.
- **Variable objetivo:** `NON_COMPLIANT_CONTRACT` (1 = incumple las condiciones del contrato, 0 = cumple). Es la **única etiqueta documentada** en el diccionario como variable objetivo.
- **Uso previsto del modelo:** priorizar clientes para revisión de riesgo (ranking), no decidir de forma automática la concesión o denegación de un producto.

## 1.5 Preguntas de negocio

| # | Pregunta | Dónde se responde |
|---|---|---|
| P1 | ¿Qué proporción de clientes incumple y cómo varía por producto, edad, ingresos, ocupación y situación de vivienda? | EDA y dashboard |
| P2 | ¿Cómo utilizan los clientes sus tarjetas (uso del límite, pagos frente a saldo, disposiciones en cajero)? | EDA de BEHAVIOURAL y dashboard |
| P3 | ¿Existe relación entre el uso de la tarjeta y el incumplimiento contractual? | EDA (subconjunto con datos de tarjeta) |
| P4 | ¿Qué calidad tienen los datos y qué incidencias limitan el análisis? | Informe de calidad |
| P5 | ¿Puede un modelo multivariable ordenar a los clientes por riesgo mejor que el scoring actual de FinPlus? | Machine Learning |
| P6 | ¿Qué variables se asocian más al riesgo y son coherentes con el negocio? | Interpretación del modelo |

## 1.6 Hipótesis contrastables

Cada hipótesis indica cómo se contrastará. Se aceptará o rechazará en función de la evidencia, sin forzar el resultado.

| # | Hipótesis | Contraste previsto |
|---|---|---|
| H1 | Los clientes con mayor carga financiera (ratio `INSTALLMENT` / `TOTAL_INCOME`) presentan una tasa de incumplimiento mayor | Tasa de incumplimiento por cuantiles del ratio y test chi-cuadrado |
| H2 | Los clientes que usan una mayor proporción del límite de su tarjeta incumplen más | Tasa de incumplimiento por tramos de utilización media (solo clientes con tarjeta) |
| H3 | Los clientes con más solicitudes de préstamo denegadas en el pasado incumplen más | Tasa de incumplimiento según `NUM_STATUS_DENIED` |
| H4 | La tasa de incumplimiento difiere entre PRODUCT 1 y PRODUCT 2 | Comparación de proporciones con intervalo de confianza |
| H5 | Un modelo multivariable mejora el ranking de riesgo respecto a `PROACTIVE_SCORING` usado por sí solo | PR-AUC y ROC-AUC en test con intervalos bootstrap frente al baseline |
| H6 | `BEHAVIORAL_SCORING` aporta información posterior al hecho y puede inflar artificialmente el rendimiento | Comparación del modelo con y sin esa variable |

## 1.7 Alcance

**Dentro del alcance**
- Los 162.977 clientes de `CLIENTS.csv` y los 1,72 millones de registros mensuales de `BEHAVIOURAL.csv` (diciembre de 2013 a diciembre de 2021).
- Pipeline batch local en PySpark, informe de calidad, EDA, KPIs, un modelo supervisado de incumplimiento y dashboard ejecutivo.

**Fuera del alcance (y por qué)**
- **Abandono, rentabilidad futura y propensión de compra:** no existe ninguna etiqueta validada para estos objetivos, así que no pueden estimarse de forma válida.
- **Pérdida esperada en euros:** no hay datos de importes impagados ni de recuperaciones.
- **Despliegue en producción, streaming o cloud de pago:** no lo exige el enunciado y no aporta valor con este volumen.
- **Corrección de incidencias no confirmadas por FinPlus:** se documentan y se tratan de forma explícita, pero no se "inventan" correcciones.

## 1.8 Qué no se puede concluir con estos datos

- **Causalidad:** el análisis identifica asociaciones, no causas. Por ejemplo, que un uso alto de la tarjeta se asocie al incumplimiento no implica que lo provoque.
- **Orden temporal:** `CLIENTS.csv` no tiene fecha de contrato ni fecha de la etiqueta. No se puede garantizar que los datos de tarjeta sean anteriores al incumplimiento, ni hacer una validación temporal real.
- **Generalización al conjunto de clientes con tarjeta:** los datos de comportamiento solo cubren al 28 % de los clientes. Las conclusiones sobre tarjetas no se extrapolan al resto.
- **Uso en decisiones individuales automáticas:** el modelo se valida para priorizar revisiones, no para denegar productos sin intervención humana.

## 1.9 Supuestos

- `CLIENT_ID` identifica de forma única a un cliente (se verificará en el pipeline).
- Todos los importes están en euros (se verificará con la columna `CURRENCY`).
- La etiqueta `NON_COMPLIANT_CONTRACT` es correcta tal y como la entrega FinPlus.
- Los registros de BEHAVIOURAL representan el estado mensual de cada tarjeta.

## 1.10 Restricciones

- **Técnicas:** ejecución local con Docker; Python y PySpark obligatorios en el procesamiento.
- **Datos:** clase objetivo desbalanceada (alrededor del 8 % de positivos), nulos relevantes en varias variables (por ejemplo, `REACTIVE_SCORING` y `CAR_AGE`) e incoherencias entre diccionario y ficheros.
- **Éticas y legales:** datos seudonimizados; no se intentará identificar personas ni se publicarán datos. Se revisará si el modelo trata de forma desigual a grupos por sexo o edad, porque son variables sensibles en decisiones de crédito.
- **Plazo:** entrega única el 20 de diciembre de 2026 a las 12:00.

## 1.11 Riesgos del proyecto

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Fuga de información (variables posteriores a la etiqueta) | Métricas irreales que no se mantendrían en producción | Análisis de disponibilidad temporal de cada variable y experimento con y sin variables dudosas |
| Desbalanceo de clases | Un modelo trivial obtendría un 92 % de accuracy | Métricas adecuadas (PR-AUC, recall en el top de riesgo) y partición estratificada |
| Baja cobertura de datos de tarjeta | Sesgo si se tratan los nulos como ceros | Indicador explícito de "tiene tarjeta" y análisis separado |
| Incidencias en el diccionario | Interpretaciones erróneas | Registro de incidencias y supuestos explícitos |

## 1.12 Requisitos

**Funcionales**
- RF1. Ingerir los ficheros originales con esquema explícito y guardar una copia sin modificar (bronze).
- RF2. Ejecutar controles de calidad (unicidad, nulos, rangos, dominios y coherencias) y generar un informe.
- RF3. Limpiar y tipar los datos (silver) y construir una tabla analítica a nivel cliente (gold).
- RF4. Calcular y exportar los KPIs para el dashboard.
- RF5. Entrenar, evaluar y comparar modelos frente a baselines.
- RF6. Presentar los resultados en un dashboard con filtros por producto y segmento.

**Técnicos**
- RT1. Python y PySpark en el procesamiento; Spark MLlib en el modelado.
- RT2. Entorno reproducible con Docker y docker-compose, con versión de imagen fijada.
- RT3. Control de versiones con Git y GitHub, con historial de los tres integrantes.
- RT4. Persistencia en formato Parquet; exportación a CSV para Tableau.
- RT5. README con instrucciones exactas de ejecución.

## 1.13 Criterios de éxito

| Tipo | Criterio |
|---|---|
| Datos | Todas las incidencias detectadas quedan documentadas con su tratamiento; el pipeline se ejecuta de principio a fin sin pasos manuales |
| Analítico | Cada hipótesis H1-H6 queda aceptada o rechazada con evidencia |
| Modelo | El modelo supera a los dos baselines (clasificador trivial y `PROACTIVE_SCORING`) en PR-AUC sobre el conjunto de test, con intervalos de confianza que lo respalden; si no los supera, se documenta y se explica |
| Negocio | El dashboard responde a las preguntas P1-P6 y muestra cuántos incumplidores se capturan revisando el 10 % de clientes con mayor riesgo |
| Reproducibilidad | Un miembro del equipo que no haya escrito el código puede reproducir los resultados siguiendo el README |

## 1.14 Interesados

| Interesado | Interés |
|---|---|
| Comité de dirección de FinPlus | Visión de la cartera y recomendaciones accionables |
| Área de Riesgos | Herramienta para priorizar revisiones de clientes |
| Área de Datos / IT | Calidad de la información y pipeline mantenible |
| Clientes | Trato justo y no discriminatorio |
