# Informe de calidad de datos · FinPlus Analytics Challenge

**Responsable:** Andrea Belaunzaran · **Notebook:** `notebooks/02_calidad_silver.ipynb`
**Evidencias:** `reports/calidad_controles.csv` (67 controles: 46 incidencias, 21 OK) y `reports/calidad_nulos_clients.csv`

## 1. Metodología

Los controles se ejecutan sobre la capa bronze, que es una copia fiel de los ficheros originales. Se agrupan en ocho tipos: unicidad, completitud, dominio frente al diccionario, rango, coherencia entre campos, formato, temporalidad e integridad referencial.

Criterio general, siguiendo el enunciado: **las incidencias se documentan y no se corrigen sin confirmación de FinPlus.** En la capa silver solo se aplican transformaciones técnicas (tipos, nombres y formatos) y se **marcan** los registros dudosos con columnas `FLAG_*`, sin eliminarlos. Así cada análisis posterior puede decidir si incluirlos o no, y el impacto se puede medir.

Las imputaciones de valores numéricos **no se hacen en silver**, sino dentro del pipeline de Machine Learning y calculadas solo con datos de entrenamiento, para evitar la fuga de información.

## 2. Controles superados

| Control | Resultado |
|---|---|
| Cabeceras de los CSV frente al esquema explícito | Coinciden (lectura con `enforceSchema = False`) |
| Filas que no encajan con los tipos del esquema | 0 en ambos ficheros |
| `CLIENT_ID` único en CLIENTS | Sí, 162.977 valores distintos (se confirma el supuesto del enunciado) |
| Duplicados por (`CONTRACT_ID`, `DATE`) | 0 |
| Contratos asignados a más de un cliente | 0 |
| Clientes de BEHAVIOURAL inexistentes en CLIENTS | 0 |
| Edades fuera de 18-100, ingresos o importes ≤ 0, scorings fuera de [0, 1] | 0 |
| `NUMBER_DRAWINGS_ATM` > `NUMBER_DRAWINGS` | 0 |
| Divisa distinta de euros | 0 |

## 3. Registro de incidencias

| ID | Tabla | Incidencia | Evidencia | Impacto | Tratamiento |
|---|---|---|---|---|---|
| INC-01 | BEHAVIOURAL | La columna se llama `CREDICT_CARD_BALANCE` (errata); el diccionario dice `CREDIT_CARD_BALANCE` | Cabecera del CSV | Bajo | Se renombra en silver a `CREDIT_CARD_BALANCE`. Bronze conserva el nombre original |
| INC-02 | BEHAVIOURAL | `DATE` en formato ISO `yyyy-MM-dd`; el diccionario indica `dd/mm/YYYY` | 100 % de las filas en ISO; 0 en el formato del diccionario | Bajo | Se convierte a tipo `date` con el formato observado |
| INC-03 | Diccionario | El diccionario nombra el fichero `CLIENT.CSV`; el fichero real es `CLIENTS.csv` | Nombre del fichero | Nulo | Solo se documenta |
| INC-04 | CLIENTS | `EDUCATION`: el diccionario incluye "Bachelor", que no aparece en los datos | Control de dominio | Bajo | Se documenta; los nulos (24,3 %) pasan a la categoría "Unknown" |
| INC-05 | CLIENTS | `MARITAL_STATUS`: el diccionario incluye "Divorced" y "Widow", que no aparecen | Solo hay Married y Single | Medio: posible agregación previa no documentada | Se documenta; 2 nulos pasan a "Unknown" |
| INC-06 | CLIENTS | `OCCUPATION` usa "Unemploy" en lugar de "Unemployed" | 14 clientes | Bajo | Se unifica la etiqueta a "Unemployed" (mismo significado, sin cambiar el dato) |
| INC-07 | CLIENTS | `TOTAL_INCOME` se define como ingreso **anual**, pero la mediana es 1.782 € | Mediana y percentiles | **Alto**: afecta a ratios como cuota / ingresos | No se reescala (no confirmado por FinPlus). Se usa en ratios relativos y se declara como limitación. 136 valores por encima del percentil 99,9 (10.800 €) se marcan con `FLAG_INCOME_OUTLIER` |
| INC-08 | CLIENTS | `INSTALLMENT` mayor que `TOTAL_INCOME` | 14 clientes | Bajo | `FLAG_INSTALLMENT_GT_INCOME` |
| INC-09 | CLIENTS | `CAR_AGE` mayor que la edad del cliente | 1.943 clientes (1,2 %) | Medio | `FLAG_CAR_AGE_INCOHERENT`. Probablemente es la antigüedad del coche y no los años que el cliente lo posee, como dice el diccionario |
| INC-10 | CLIENTS | `CAR_AGE` nulo en el 66 % | Nulo en el 100 % de clientes con `OWN_INSURANCE_CAR = N` (107.548) y en solo 2 con `Y` | Medio | Nulo **estructural**: el cliente no tiene coche asegurado. Se mantiene el nulo y se documenta la relación |
| INC-11 | CLIENTS | Bloque `LOAN_*` y `NUM_STATUS_*` nulo en los mismos 8.770 clientes (5,4 %) | Ningún cliente tiene `NUM_PREVIOUS_LOAN_APP` = 0 (el mínimo es 1) | Medio | Se interpreta como "sin solicitudes previas": se crea `HAS_PREVIOUS_LOAN_APP` y los recuentos `NUM_*` se rellenan con 0. Los importes se mantienen nulos. **Supuesto a confirmar por FinPlus** |
| INC-12 | CLIENTS | La suma de `NUM_STATUS_*` no coincide con `NUM_PREVIOUS_LOAN_APP` | 4 clientes | Bajo | Se documenta |
| INC-13 | CLIENTS | `LOAN_VARIABLE_RATE_MIN` negativa | 2 clientes (valores próximos a 0) | Bajo | Se documenta |
| INC-14 | CLIENTS | `FAMILY_SIZE` mayor que 10 | 8 clientes (máximo 18) | Bajo | Se documenta como valor atípico plausible |
| INC-15 | CLIENTS | `REACTIVE_SCORING` nulo en el 56,4 % | Control de nulos | Medio | Se crea `HAS_REACTIVE_SCORING`; la imputación se hace en el pipeline de ML |
| INC-16 | CLIENTS | `BEHAVIORAL_SCORING` descrito como "análisis a posteriori"; nulo en el 19,8 % | Diccionario | **Alto**: riesgo de fuga de información en el modelo | Se crea `HAS_BEHAVIORAL_SCORING`; en ML se evalúa con y sin esta variable |
| INC-17 | BEHAVIOURAL | Saldo negativo | 1.038 registros (0,06 %) | Bajo | `FLAG_NEGATIVE_BALANCE` (posible saldo a favor del cliente) |
| INC-18 | BEHAVIOURAL | Disposiciones negativas | 3 registros | Bajo | `FLAG_NEGATIVE_DRAWINGS` (posibles devoluciones) |
| INC-19 | BEHAVIOURAL | Límite de crédito igual a 0 | 338.109 registros (19,6 %) | **Alto** para calcular la utilización del límite | `FLAG_LIMIT_ZERO`; la utilización (saldo / límite) se deja nula cuando el límite es 0 |
| INC-20 | BEHAVIOURAL | Saldo mayor que el límite | 159.695 registros (9,3 %) | Medio | `FLAG_OVER_LIMIT`. Puede ser un sobregiro real; se mantiene porque es información de riesgo |
| INC-21 | BEHAVIOURAL | `CREDIT_CARD_DRAWINGS` ≠ ATM + POS + OTHER (diferencia > 1 €), contradiciendo el diccionario | 2.139 registros (0,12 %) | Bajo | `FLAG_DRAWINGS_INCOHERENT`; se usa el total informado |
| INC-22 | BEHAVIOURAL | No hay registros de abril de 2017 | Calendario de meses frente a meses observados | Bajo | Se documenta; los análisis temporales muestran el hueco y no lo interpolan |
| INC-23 | BEHAVIOURAL | Solo el 28,3 % de los clientes tiene datos de tarjeta | 116.931 clientes sin registros | **Alto** | Unión `left join` en gold con `HAS_CARD_DATA`; las conclusiones sobre tarjetas no se extrapolan al resto |
| INC-24 | CLIENTS | Sin fecha de contrato ni fecha de la etiqueta | Estructura del fichero | **Alto** | No se puede hacer validación temporal; se declara como limitación del modelo |

## 4. Resultado de la capa silver

| Tabla | Filas | Columnas | Formato | Cambios |
|---|---|---|---|---|
| `silver/clients` | 162.977 | 52 | Parquet | Textos sin espacios, Y/N → 1/0, categorías "Unknown", `OCCUPATION` unificada, recuentos de solicitudes a 0, 3 indicadores `HAS_*` y 3 `FLAG_*` |
| `silver/behavioural` | 1.724.854 | 21 | Parquet particionado por `YEAR` | `DATE` como fecha, `MONTH` y `YEAR`, columna renombrada, recuentos a entero, 5 `FLAG_*`, se elimina `CURRENCY` (constante) |

No se ha eliminado ninguna fila: el número de registros de silver coincide con el de bronze.

## 5. Preguntas abiertas para FinPlus

1. ¿`TOTAL_INCOME` es mensual o anual?
2. ¿Los nulos del bloque `LOAN_*` corresponden a clientes sin solicitudes previas?
3. ¿Qué significa un límite de tarjeta igual a 0 (tarjeta cancelada, bloqueada o sin activar)?
4. ¿En qué momento se calcula `BEHAVIORAL_SCORING` respecto a la etiqueta de incumplimiento?
5. ¿Las categorías Divorced, Widow y Bachelor se agruparon antes de entregar los datos?
