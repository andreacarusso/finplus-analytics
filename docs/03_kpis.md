# 3. Definición de KPIs · FinPlus Analytics Challenge

**Equipo:** Iñigo Erce · Andrea Belaunzaran · Anastasia Laguera  
**Asignatura:** Fundamentos de Big Data · Grado en Ciencia de Datos · Curso 2026-2027  
**Checkpoint:** 4 y 6 · Análisis exploratorio y comunicación de resultados
**Versión:** 1.0 · diciembre de 2026

---

## 3.1 Objetivo

El objetivo de este documento es definir los indicadores clave de rendimiento (KPIs) que se utilizarán para analizar la cartera de clientes de FinPlus y evaluar el riesgo de incumplimiento de sus contratos.

Estos indicadores permitirán transformar los datos disponibles en información útil para la toma de decisiones, facilitando la identificación de patrones financieros, la comparación entre segmentos de clientes y la evaluación de los resultados del modelo predictivo.

Se proponen seis indicadores relacionados con las principales dimensiones del negocio: incumplimiento contractual, exposición financiera, carga económica, comportamiento de las tarjetas, utilización de canales digitales y capacidad predictiva del modelo.

Los KPIs se utilizarán durante el análisis exploratorio de datos (EDA) y posteriormente se incorporarán al dashboard desarrollado en Tableau.

## 3.2 Definición de los indicadores

### KPI 1. Tasa de incumplimiento contractual

**Descripción**

Mide el porcentaje de clientes que incumplen las condiciones de sus contratos respecto al total de clientes analizados.

Es uno de los indicadores principales del proyecto, ya que permite conocer la proporción de clientes que presentan un riesgo de incumplimiento para FinPlus.

**Fórmula**

\[
\text{Tasa de incumplimiento} =
\frac{\text{Clientes incumplidores}}
{\text{Total de clientes}} \times 100
\]

**Fuente de datos**

- Dataset: `CLIENTS.csv`.
- Variable: `NON_COMPLIANT_CONTRACT`.
- Codificación: 1 = incumple, 0 = cumple.

**Granularidad**

Nivel de cliente (`CLIENT_ID`).

**Utilidad para el negocio**

Permite conocer la dimensión del incumplimiento dentro de la cartera de clientes. También facilita comparar la tasa de incumplimiento entre diferentes segmentos, como productos financieros, tramos de edad, ingresos y ocupaciones.

**Limitaciones**

El indicador depende de la correcta clasificación de los clientes mediante la variable `NON_COMPLIANT_CONTRACT`. Además, permite medir la proporción de incumplimientos registrados, pero no identifica por sí solo sus causas ni cuantifica las pérdidas económicas asociadas.

### KPI 2. Exposición financiera total

**Descripción**

Mide el importe total asociado a los productos financieros de los clientes. También permite identificar qué parte de dicha exposición corresponde a clientes que presentan incumplimientos contractuales.

**Fórmula**

Exposición financiera total:

\[
\text{Exposición total} = \sum AMOUNT\_PRODUCT
\]

Exposición correspondiente a clientes incumplidores:

\[
\text{Exposición incumplidores} =
\sum AMOUNT\_PRODUCT
\quad \text{para } NON\_COMPLIANT\_CONTRACT = 1
\]

**Fuente de datos**

- Dataset: `CLIENTS.csv`.
- Variables: `AMOUNT_PRODUCT` y `NON_COMPLIANT_CONTRACT`.

**Granularidad**

Nivel de cliente y agregado de toda la cartera.

**Utilidad para el negocio**

Permite dimensionar económicamente la cartera de productos financieros y conocer qué volumen de exposición está asociado a clientes incumplidores. Esta información puede ayudar a priorizar la supervisión y la gestión del riesgo financiero.

**Limitaciones**

La exposición financiera no debe interpretarse directamente como pérdida económica. El importe de los productos no representa necesariamente el dinero que FinPlus dejaría de recuperar en caso de incumplimiento. También será necesario comprobar la interpretación, las unidades de medida y la disponibilidad de `AMOUNT_PRODUCT` en el diccionario de datos.

### KPI 3. Ratio medio de carga financiera

**Descripción**

Mide la proporción de los ingresos de los clientes que se destina al pago de sus cuotas financieras. Permite estudiar la relación entre la capacidad económica de los clientes y el riesgo de incumplimiento contractual.

**Fórmula**

\[
\text{Ratio de carga financiera} =
\frac{INSTALLMENT}{TOTAL\_INCOME} \times 100
\]

El indicador se calculará para cada cliente y posteriormente se obtendrá el promedio de los clientes con datos válidos.

**Fuente de datos**

- Dataset: `CLIENTS.csv`.
- Variables: `INSTALLMENT` y `TOTAL_INCOME`.

**Granularidad**

Nivel de cliente, con posibilidad de realizar comparaciones entre diferentes segmentos.

**Utilidad para el negocio**

Permite identificar clientes que destinan una proporción elevada de sus ingresos al pago de cuotas. También facilita analizar si existe una relación entre una mayor carga financiera y una mayor tasa de incumplimiento, contrastando la hipótesis H1 del planteamiento de negocio.

**Limitaciones**

Los resultados pueden verse afectados por valores nulos, ingresos iguales a cero o datos inconsistentes. Además, este indicador considera la cuota y los ingresos disponibles, pero no contempla necesariamente todos los gastos y obligaciones económicas del cliente.

### KPI 4. Utilización media del límite de crédito de las tarjetas

**Descripción**

Mide el porcentaje medio del límite de crédito que utilizan los clientes en sus tarjetas bancarias. Permite estudiar el comportamiento financiero de los usuarios y comprobar si una mayor utilización del crédito está relacionada con un mayor riesgo de incumplimiento.

**Fórmula**

\[
\text{Utilización del crédito} =
\frac{\text{Saldo utilizado}}
{\text{Límite de crédito}} \times 100
\]

Se calculará la utilización mensual y posteriormente se obtendrán los valores agregados a nivel de cliente, teniendo en cuenta los diferentes periodos disponibles.

**Fuente de datos**

- Dataset: `BEHAVIOURAL.csv`.
- Variables: saldo de la tarjeta y límite de crédito.
- Los nombres exactos de las variables se verificarán mediante `Data_Dictionary.xlsx` y la tabla Gold.

**Granularidad**

Los datos originales tienen granularidad de tarjeta y mes. Posteriormente se agregarán a nivel de cliente para su análisis.

**Utilidad para el negocio**

Permite identificar clientes que utilizan una proporción elevada de su crédito disponible. También facilita estudiar si los niveles de utilización de las tarjetas presentan diferencias entre clientes cumplidores e incumplidores, contrastando la hipótesis H2 del planteamiento de negocio.

**Limitaciones**

Los datos de comportamiento de tarjetas solo están disponibles para aproximadamente el 28 % de los clientes. Por tanto, los resultados no representan necesariamente a toda la cartera. También será necesario controlar límites iguales a cero, valores nulos y posibles anomalías en los saldos.

### KPI 5. Porcentaje de clientes digitales

**Descripción**

Mide el porcentaje de clientes que utilizan los canales o servicios digitales de FinPlus respecto al total de clientes analizados.

Este indicador pretende conocer el grado de utilización de los canales digitales dentro de la cartera de clientes.

**Fórmula**

\[
\text{Clientes digitales (\%)} =
\frac{\text{Número de clientes digitales}}
{\text{Total de clientes válidos}} \times 100
\]

**Fuente de datos**

- Dataset: `CLIENTS.csv`.
- Variable: pendiente de identificar y verificar mediante `Data_Dictionary.xlsx`.

**Granularidad**

Nivel de cliente (`CLIENT_ID`).

**Utilidad para el negocio**

Permite conocer el grado de utilización de los canales digitales entre los clientes de FinPlus. También facilita comparar las características financieras y las tasas de incumplimiento entre clientes digitales y no digitales.

**Limitaciones**

La interpretación del indicador dependerá de cómo esté definida la variable que identifica a los clientes digitales. Será necesario comprobar que existe una variable adecuada en los datos disponibles. Si no existe, se descartará este KPI o se sustituirá por otro indicador respaldado por las fuentes.

### KPI 6. Captura de clientes incumplidores por el modelo predictivo

**Descripción**

Mide la capacidad del modelo de Machine Learning para identificar clientes incumplidores dentro del 10 % de clientes con mayor riesgo estimado.

Este indicador permite evaluar la utilidad práctica del modelo desde la perspectiva del negocio, teniendo en cuenta que FinPlus dispone de recursos limitados para revisar a todos sus clientes.

**Fórmula**

\[
\text{Captura del modelo (\%)} =
\frac{\text{Incumplidores identificados en el top 10 \%}}
{\text{Total de incumplidores}} \times 100
\]

**Fuente de datos**

- Dataset: `CLIENTS.csv`.
- Variable objetivo: `NON_COMPLIANT_CONTRACT`.
- Resultados del modelo: probabilidades de riesgo generadas por el modelo de Machine Learning desarrollado por Anastasia.

**Granularidad**

Nivel de cliente (`CLIENT_ID`), considerando los resultados obtenidos sobre el conjunto de prueba (*test*).

**Utilidad para el negocio**

Permite evaluar cuántos clientes incumplidores podría identificar FinPlus si únicamente pudiera revisar el 10 % de los clientes considerados de mayor riesgo.

Este indicador ayuda a valorar si el modelo permite priorizar los recursos de supervisión de forma eficiente. También permitirá comparar el rendimiento del modelo desarrollado con el scoring actual de FinPlus.

**Limitaciones**

El resultado depende del rendimiento del modelo, de la distribución de los clientes incumplidores y del criterio utilizado para seleccionar al 10 % de mayor riesgo. Además, se calculará sobre el conjunto de prueba, por lo que sus resultados no garantizan el mismo rendimiento en futuras aplicaciones.

---

## 3.3 Consideraciones generales

Los seis indicadores propuestos permiten analizar diferentes dimensiones del negocio: el incumplimiento contractual, la exposición financiera, la carga económica de los clientes, el comportamiento de las tarjetas, la utilización de canales digitales y la capacidad predictiva del modelo.

Antes de realizar los cálculos definitivos, será necesario comprobar los nombres, tipos y significados de las variables mediante el diccionario de datos, así como revisar la presencia de valores nulos, duplicados y registros anómalos.

Asimismo, los indicadores deberán calcularse utilizando la granularidad adecuada para cada fuente de información, evitando duplicidades y agregaciones incorrectas.

En el caso de los indicadores relacionados con las tarjetas, los resultados deberán interpretarse teniendo en cuenta que la información de comportamiento solo está disponible para una parte de los clientes.

Por último, los indicadores relacionados con el modelo predictivo se calcularán una vez estén disponibles sus resultados, coordinando su definición con el bloque de Machine Learning.

## 3.4 Relación de los KPIs con los objetivos del proyecto

| KPI | Objetivo de negocio relacionado | Aplicación |
|---|---|---|
| KPI 1. Tasa de incumplimiento | Conocer la proporción de clientes que incumplen sus contratos | EDA y dashboard |
| KPI 2. Exposición financiera total | Dimensionar la exposición económica de la cartera | EDA y dashboard |
| KPI 3. Ratio de carga financiera | Analizar la relación entre ingresos, cuotas e incumplimiento (H1) | EDA y dashboard |
| KPI 4. Utilización del límite de crédito | Analizar el comportamiento de las tarjetas y su relación con el incumplimiento (H2) | EDA y dashboard |
| KPI 5. Porcentaje de clientes digitales | Caracterizar la utilización de canales digitales | EDA y dashboard, si existe información disponible |
| KPI 6. Captura del modelo | Evaluar la capacidad del modelo para detectar incumplidores | Machine Learning y dashboard |

Los resultados de estos indicadores servirán como base para el análisis exploratorio y para la construcción del dashboard ejecutivo en Tableau, permitiendo responder a las principales preguntas de negocio planteadas por FinPlus.