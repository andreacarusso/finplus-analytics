
# 3. Definición de KPIs · FinPlus Analytics Challenge

**Equipo:** Iñigo Erce · Andrea Belaunzaran · Anastasia Laguera  
**Asignatura:** Fundamentos de Big Data · Grado en Ciencia de Datos · Curso 2026-2027  
**Checkpoint:** 4 y 6 · Análisis exploratorio y comunicación de resultados  
**Versión:** 2.0 · diciembre de 2026

---

## 3.1 Objetivo

El objetivo de este documento es definir los indicadores clave de rendimiento (KPIs) utilizados para analizar la cartera de clientes de FinPlus y evaluar el riesgo de incumplimiento de sus contratos.

Estos indicadores permiten transformar los datos disponibles en información útil para la toma de decisiones, facilitando la identificación de patrones financieros, la comparación entre segmentos de clientes y la evaluación de los resultados del modelo predictivo.

Se han definido seis indicadores relacionados con las principales dimensiones del negocio: incumplimiento contractual, exposición financiera, carga económica, comportamiento de las tarjetas, utilización de canales digitales y capacidad predictiva del modelo.

Los KPIs se utilizan durante el análisis exploratorio de datos (EDA) y se incorporan posteriormente a los dashboards desarrollados en Tableau.

## 3.2 Definición de los indicadores

### KPI 1. Tasa de incumplimiento contractual

**Descripción**

Mide el porcentaje de clientes que incumplen las condiciones de sus contratos respecto al total de clientes analizados.

Es uno de los indicadores principales del proyecto, ya que permite conocer la proporción de clientes que presentan un riesgo de incumplimiento para FinPlus.

**Fórmula**

$$
\text{Tasa de incumplimiento} =
\frac{\text{Clientes incumplidores}}
{\text{Total de clientes}} \times 100
$$

En el cálculo se consideran clientes únicos mediante `CLIENT_ID`.

**Fuente de datos**

- Dataset: `CLIENTS.csv`.
- Variable: `NON_COMPLIANT_CONTRACT`.
- Identificador: `CLIENT_ID`.
- Codificación: 1 = incumple, 0 = cumple.

**Granularidad**

Nivel de cliente (`CLIENT_ID`).

**Resultado obtenido**

La tasa de incumplimiento contractual es del **8,12 %**.

**Utilidad para el negocio**

Permite conocer la dimensión del incumplimiento dentro de la cartera de clientes. También facilita comparar la tasa de incumplimiento entre diferentes segmentos, como productos financieros, tramos de edad, ingresos y ocupaciones.

**Limitaciones**

El indicador depende de la correcta clasificación de los clientes mediante la variable `NON_COMPLIANT_CONTRACT`. Además, permite medir la proporción de incumplimientos registrados, pero no identifica por sí solo sus causas ni cuantifica las pérdidas económicas asociadas.

### KPI 2. Exposición financiera total

**Descripción**

Mide el importe total asociado a los productos financieros de los clientes. También permite identificar qué parte de dicha exposición corresponde a clientes que presentan incumplimientos contractuales.

**Fórmula**

Exposición financiera total:

$$
\text{Exposición total} = \sum AMOUNT\_PRODUCT
$$

Exposición correspondiente a clientes incumplidores:

$$
\text{Exposición incumplidores} =
\sum AMOUNT\_PRODUCT
\quad \text{para } NON\_COMPLIANT\_CONTRACT = 1
$$

Los importes se convierten a formato numérico antes de realizar las agregaciones.

**Fuente de datos**

- Dataset: `CLIENTS.csv`.
- Variables: `AMOUNT_PRODUCT` y `NON_COMPLIANT_CONTRACT`.
- Identificador: `CLIENT_ID`.

**Granularidad**

Nivel de cliente y agregado de toda la cartera.

**Resultados obtenidos**

- Exposición financiera total: **1.172.357.357,16 €**.
- Exposición correspondiente a clientes incumplidores: **88.628.364,08 €**.

**Utilidad para el negocio**

Permite dimensionar económicamente la cartera de productos financieros y conocer qué volumen de exposición está asociado a clientes incumplidores. Esta información puede ayudar a priorizar la supervisión y la gestión del riesgo financiero.

**Limitaciones**

La exposición financiera no debe interpretarse directamente como pérdida económica. El importe de los productos no representa necesariamente el dinero que FinPlus dejaría de recuperar en caso de incumplimiento. También es importante considerar la interpretación y las unidades de medida de `AMOUNT_PRODUCT`.

### KPI 3. Ratio medio de carga financiera

**Descripción**

Mide la proporción de los ingresos de los clientes que se destina al pago de sus cuotas financieras. Permite estudiar la relación entre la capacidad económica de los clientes y el riesgo de incumplimiento contractual.

**Fórmula**

$$
\text{Ratio de carga financiera} =
\frac{INSTALLMENT}{TOTAL\_INCOME} \times 100
$$

El indicador se calcula para cada cliente y posteriormente se obtiene el promedio de los clientes con datos válidos.

**Fuente de datos**

- Dataset: `CLIENTS.csv` y tabla analítica Gold.
- Variables originales: `INSTALLMENT` y `TOTAL_INCOME`.
- Variable utilizada en el análisis: `DEBT_RATIO`.

**Granularidad**

Nivel de cliente, con posibilidad de realizar comparaciones entre diferentes segmentos.

**Resultado obtenido**

La carga financiera media de los clientes es del **18,11 %**.

**Utilidad para el negocio**

Permite identificar clientes que destinan una proporción elevada de sus ingresos al pago de cuotas. También facilita analizar si existe una relación entre una mayor carga financiera y una mayor tasa de incumplimiento, contrastando la hipótesis H1 del planteamiento de negocio.

**Limitaciones**

Los resultados pueden verse afectados por valores nulos, ingresos iguales a cero o datos inconsistentes. Además, este indicador considera la cuota y los ingresos disponibles, pero no contempla necesariamente todos los gastos y obligaciones económicas del cliente.

### KPI 4. Utilización media del límite de crédito de las tarjetas

**Descripción**

Mide el porcentaje medio del límite de crédito que utilizan los clientes en sus tarjetas bancarias. Permite estudiar el comportamiento financiero de los usuarios y comprobar si una mayor utilización del crédito está relacionada con un mayor riesgo de incumplimiento.

**Fórmula**

$$
\text{Utilización del crédito} =
\frac{\text{Saldo utilizado}}
{\text{Límite de crédito}} \times 100
$$

Se utiliza la variable de utilización media agregada a nivel de cliente, calculada a partir del comportamiento mensual de las tarjetas.

**Fuente de datos**

- Dataset original: `BEHAVIOURAL.csv`.
- Tabla analítica: Gold, exportada para Tableau en `clientes.csv`.
- Variable utilizada: `CARD_AVG_Utilization`.
- Los datos originales contienen información de comportamiento de las tarjetas por contrato y mes.

**Granularidad**

Los datos originales tienen granularidad de tarjeta y mes. Posteriormente se agregan a nivel de cliente para su análisis.

**Resultado obtenido**

La utilización media del límite de crédito de las tarjetas es del **32,84 %**.

**Utilidad para el negocio**

Permite identificar clientes que utilizan una proporción elevada de su crédito disponible. También facilita estudiar si los niveles de utilización de las tarjetas presentan diferencias entre clientes cumplidores e incumplidores, contrastando la hipótesis H2 del planteamiento de negocio.

**Limitaciones**

Los datos de comportamiento de tarjetas solo están disponibles para aproximadamente el **28,1 % de los clientes**. Por tanto, el resultado no representa necesariamente a toda la cartera. También es necesario controlar límites iguales a cero, valores nulos y posibles anomalías en los saldos.

### KPI 5. Porcentaje de clientes digitales

**Descripción**

Mide el porcentaje de clientes que utilizan los canales o servicios digitales de FinPlus respecto al total de clientes analizados.

Este indicador permite conocer el grado de utilización de los canales digitales dentro de la cartera de clientes.

**Fórmula**

$$
\text{Clientes digitales (\%)} =
\frac{\text{Número de clientes digitales}}
{\text{Total de clientes válidos}} \times 100
$$

**Fuente de datos**

- Dataset: `CLIENTS.csv`.
- Información de clasificación o utilización de canales digitales empleada en la tabla analítica.
- Identificador: `CLIENT_ID`.

**Granularidad**

Nivel de cliente (`CLIENT_ID`).

**Resultado obtenido**

El porcentaje de clientes digitales es del **5,61 %**.

**Utilidad para el negocio**

Permite conocer el grado de utilización de los canales digitales entre los clientes de FinPlus. También facilita comparar las características financieras y las tasas de incumplimiento entre clientes digitales y no digitales.

**Limitaciones**

La interpretación del indicador depende de la definición de cliente digital utilizada en los datos. Por ello, debe tenerse en cuenta el criterio de clasificación aplicado y la disponibilidad de información para los clientes analizados.

### KPI 6. Captura de clientes incumplidores por el modelo predictivo

**Descripción**

Mide la capacidad del modelo de Machine Learning para identificar clientes incumplidores dentro del 10 % de clientes con mayor riesgo estimado.

Este indicador permite evaluar la utilidad práctica del modelo desde la perspectiva del negocio, teniendo en cuenta que FinPlus dispone de recursos limitados para revisar a todos sus clientes.

**Fórmula**

$$
\text{Captura del modelo (\%)} =
\frac{\text{Incumplidores identificados en el top 10 \%}}
{\text{Total de incumplidores}} \times 100
$$

**Fuente de datos**

- Dataset: `CLIENTS.csv`.
- Variable objetivo: `NON_COMPLIANT_CONTRACT`.
- Resultados del modelo: probabilidades de riesgo generadas por el modelo de Machine Learning.
- Modelo utilizado: `LR_card`.
- Conjunto de evaluación: test.

**Granularidad**

Nivel de cliente (`CLIENT_ID`), considerando los resultados obtenidos sobre el conjunto de prueba (*test*).

**Resultado obtenido**

El modelo `LR_card` alcanza una captura del **28,65 %** de los clientes incumplidores al revisar únicamente el 10 % de los clientes con mayor riesgo estimado.

**Utilidad para el negocio**

Permite evaluar cuántos clientes incumplidores podría identificar FinPlus si únicamente pudiera revisar el 10 % de los clientes considerados de mayor riesgo.

Este indicador ayuda a valorar si el modelo permite priorizar los recursos de supervisión de forma eficiente. También permite comparar el rendimiento del modelo desarrollado con el scoring actual de FinPlus.

**Limitaciones**

El resultado depende del rendimiento del modelo, de la distribución de los clientes incumplidores y del criterio utilizado para seleccionar al 10 % de mayor riesgo. Además, se calcula sobre el conjunto de prueba, por lo que sus resultados no garantizan el mismo rendimiento en futuras aplicaciones.

El valor obtenido corresponde al modelo `LR_card`, sin utilizar la variable `BEHAVIORAL_SCORING` como predictor.

---

## 3.3 Consideraciones generales

Los seis indicadores permiten analizar diferentes dimensiones del negocio: el incumplimiento contractual, la exposición financiera, la carga económica de los clientes, el comportamiento de las tarjetas, la utilización de canales digitales y la capacidad predictiva del modelo.

Los cálculos se realizan utilizando la granularidad adecuada para cada fuente de información, evitando duplicidades y agregaciones incorrectas. Para ello, se consideran los identificadores de cliente y las transformaciones realizadas durante la integración de los datos.

Es necesario tener en cuenta la presencia de valores nulos, duplicados y registros anómalos, ya que pueden afectar a la interpretación de los resultados.

En el caso de los indicadores relacionados con las tarjetas, los resultados deben interpretarse teniendo en cuenta que la información de comportamiento solo está disponible para aproximadamente el 28,1 % de los clientes. Por tanto, los indicadores de saldo y utilización representan únicamente a ese segmento.

Asimismo, los indicadores relacionados con el modelo predictivo se evalúan sobre el conjunto de prueba, evitando utilizar los mismos datos empleados para su entrenamiento.

Para valorar la incertidumbre de las métricas del modelo se han calculado intervalos de confianza mediante bootstrap, con un nivel de confianza del 95 %. Los resultados obtenidos para `LR_card` son:

- PR-AUC: 20,78 % (IC 95 %: 19,57–22,28 %).
- ROC-AUC: 72,73 % (IC 95 %: 71,76–73,77 %).
- Recall Top 10 %: 28,65 % (IC 95 %: 27,25–30,43 %).

Estos intervalos permiten reflejar la variabilidad de las estimaciones y aportan información adicional sobre la fiabilidad de los resultados del modelo.

## 3.4 Relación de los KPIs con los objetivos del proyecto

| KPI | Objetivo de negocio relacionado | Aplicación |
|---|---|---|
| KPI 1. Tasa de incumplimiento | Conocer la proporción de clientes que incumplen sus contratos | EDA y dashboard |
| KPI 2. Exposición financiera total | Dimensionar la exposición económica de la cartera | EDA y dashboard |
| KPI 3. Ratio de carga financiera | Analizar la relación entre ingresos, cuotas e incumplimiento (H1) | EDA y dashboard |
| KPI 4. Utilización del límite de crédito | Analizar el comportamiento de las tarjetas y su relación con el incumplimiento (H2) | EDA y dashboard |
| KPI 5. Porcentaje de clientes digitales | Caracterizar la utilización de canales digitales | EDA y dashboard |
| KPI 6. Captura del modelo | Evaluar la capacidad del modelo para detectar incumplidores | Machine Learning y dashboard |

Los resultados de estos indicadores sirven como base para el análisis exploratorio y para la construcción de los dashboards ejecutivos en Tableau, permitiendo responder a las principales preguntas de negocio planteadas por FinPlus.