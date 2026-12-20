# Acta de seguimiento · CP7 Revisión de la nueva versión

**Fecha:** 20 de diciembre de 2026
**Revisor:** FinPlus Assistant (chat de seguimiento, según la guía del profesorado)
**Material revisado:** nueva versión del repositorio, con las evidencias de CP1 a CP7 contrastadas con las observaciones del acta anterior (acta_global_2026-12-20.md): memoria técnica y presentación en PDF (11 diapositivas), README, docs/, notebooks 05 y 06, informe de calidad y dashboard/finplus.twbx (estructura del archivo, sin abrirlo en Tableau).
**Valoración general:** con observaciones. La nueva versión es sustancialmente más completa que la anterior. Nota orientativa: no evaluable sin los descriptores de la rúbrica analítica.

## Comprobación de las observaciones anteriores

| Observación anterior | Resultado de la revisión |
|---|---|
| Referencia a MLpedia pendiente | Corregido: se citan las fichas de Regresión Logística y Gradient Boosting Classifier y por qué se consideran ambos modelos. |
| Memoria técnica y presentación ausentes del repositorio | Corregido: docs/memoria_tecnica.pdf y docs/presentacion.pdf incorporados. |
| Anexo B sobre uso de IA incompleto | Mejorado, pero incompleto: la parte de FinPlus Assistant era demasiado genérica. |
| Discrepancia entre las métricas de los baselines | Explicada y respaldada por el código. B2 en el notebook 05 / 06: PR-AUC 0,15749 / 0,15471; ROC-AUC 0,65980 / 0,65977; recall top 10 % 0,23461 / 0,23461. El comité no volvió a ejecutar los experimentos. |
| Dependencia del notebook 04 respecto al 06 | Documentada. |
| Diferencias de rendimiento por edad | Documentadas, incluida la necesidad de auditar el modelo antes de usarlo. |
| Interactividad del dashboard | Estructura de filtros visible en el .twbx; funcionamiento no verificado por el comité. |

## Observaciones pendientes y respuesta del equipo

| Observación | Respuesta del equipo |
|---|---|
| Anexo B: la referencia a FinPlus Assistant es genérica; debe describir la revisión que existe (fecha, CP7 con revisión integral de CP1 a CP7 y principales observaciones), sin inventar revisiones anteriores | El Anexo B describe ahora las dos revisiones del 20 de diciembre de 2026: la revisión integral del CP7 con sus observaciones (documentación pendiente, discrepancia de métricas, trazabilidad, riesgo de fuga de las variables de tarjeta y sesgos por edad) y esta revisión de la versión corregida. No se mencionan revisiones de otros checkpoints. |
| Calidad de datos: el informe y el README hablan de 67 controles, 46 con incidencia y 21 OK; la presentación habla de 24 incidencias | No son cifras distintas: 46 es el número de controles que dieron aviso y 24 el número de incidencias documentadas en el informe de calidad, que agrupa esos avisos por problema de fondo (varios controles apuntan al mismo problema; alguna incidencia, como INC-24, sale de la revisión de la estructura del fichero y no de un control). La diapositiva de calidad dice ahora «67 controles · 46 avisos → 24 incidencias». |
| Dashboard: el acta anterior decía «filtros comprobados», pero el comité solo vio la estructura del archivo | Corrección: la frase «filtros comprobados» del acta anterior se basaba en la estructura del .twbx, no en una prueba en Tableau. Prueba en Tableau (Andrea, 20 de diciembre): en la vista 1, «Tiene tarjeta» separa clientes con y sin tarjeta y actualiza los gráficos de riesgo; «Tipo de producto» compara Producto 1 y Producto 2; «Edad» filtra por tramos (20-29 a 60+) y modifica el gráfico de incumplimiento por edad; «Ocupación» y «Carga financiera» (baja, media, alta, muy alta) muestran cómo varía el incumplimiento por categoría. En la vista 2, la línea temporal (diciembre de 2013 a diciembre de 2021) actualiza los gráficos de saldo medio y utilización media de las tarjetas. Los KPIs no cambian con los filtros, por decisión de diseño de Iñigo: muestran siempre el total de la cartera. La memoria recoge exactamente este funcionamiento. |
| Erratas en la presentación: «digtales» (EDA) y «freante» (hipótesis) | Corregidas: «digitales» y «frente». |

## Cautelas que el comité mantiene

- No ejecutó Docker ni los notebooks: la prueba de reproducción de 46,9 minutos es una declaración del equipo.
- No comprobó el dashboard en Tableau.
- Las variables de tarjeta tienen una limitación temporal: no se puede garantizar que sean todas anteriores al incumplimiento (recogido en la memoria, H6 y Limitaciones).
- La auditoría por edad sigue siendo una limitación relevante del modelo y se explicará en la defensa.

## Evaluación de los checkpoints según el comité

| Checkpoint | Evidencia | Estado |
|---|---|---|
| CP1 Planteamiento de negocio | docs/01_planteamiento_negocio.md | Conforme |
| CP2 Arquitectura y planificación | docs/02_arquitectura.md | Conforme |
| CP3 Entorno y colaboración | Docker, README e historial Git | Con observaciones |
| CP4 Procesamiento y exploración | Notebooks 01-04 e informe de calidad | Con observaciones |
| CP5 Machine Learning | Diseño ML, notebooks 05-06 y métricas | Con observaciones |
| CP6 Comunicación ejecutiva | KPIs y dashboard | Con observaciones |
| CP7 Integración y defensa | Memoria, presentación y pipeline | Con observaciones |
