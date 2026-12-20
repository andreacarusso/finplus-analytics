# Acta de seguimiento · CP7 Integración y defensa

**Fecha:** 20 de diciembre de 2026
**Revisor:** FinPlus Assistant (chat de seguimiento, según la guía del profesorado)
**Material revisado:** memoria técnica (DOCX), repositorio (ZIP), README y docs/, notebooks 01 a 06 con salidas, src/ml_utils.py y src/run_pipeline.py, informes CSV, dashboard en PDF y configuración Docker.
**Valoración general:** con observaciones; requiere ajustes antes de entregar. Nota orientativa: no evaluable sin la rúbrica analítica.

## Observaciones del comité y respuesta del equipo

| Observación | Prioridad | Respuesta del equipo |
|---|---|---|
| Anexo B de uso de IA sin completar; se citan actas en docs/actas/ que no existen | Alta | Anexo B completado en la memoria. Se crea docs/actas/ con esta acta. |
| Falta la referencia a MLpedia en docs/04_diseno_ml.md | Alta | Añadida: fichas «Regresión Logística» (familia Lineales) y «Gradient Boosting Classifier» (familia Boosting). |
| PR-AUC de PROACTIVE_SCORING distinta en el notebook 05 (0,1575) y en el 06 (0,1547) | Alta | Misma partición: B1, recall en el 10 % (0,2346) y ROC-AUC (0,6598) coinciden. En el 06 el scoring se evalúa sobre los datos recortados a los percentiles 1-99 de train, igual que los modelos; el recorte crea empates en los extremos y la PR-AUC, sensible a empates, baja ligeramente. Explicado en la memoria (Baselines). |
| El notebook 04 lee reports/metricas_ml.csv, que genera el 06 | Alta | Documentado en README y memoria. Las cifras de EDA (KPI 6), modelo y dashboard proceden de la misma ejecución final del notebook 06. |
| El README cita docs/memoria_tecnica.pdf y docs/presentacion.pdf, que no están | Media | Se exportan y se suben a docs/ antes de la entrega. |
| Diferencias de rendimiento por edad; la edad es variable predictora | Media | Documentado en la memoria (Sesgos y Limitaciones) y en las recomendaciones: auditar por edad antes de usar el modelo. Preparado para la defensa. |
| Comprobar las interacciones del dashboard en Tableau | Media | Filtros comprobados en el .twbx (tiene tarjeta, producto, edad, ocupación y período). |

## Evidencia de reproducibilidad

Prueba desde un clon limpio el 20 de diciembre de 2026: pipeline completo (01 a 06) sin errores en 46,9 minutos. Único problema: la carpeta data/raw/ no existe al clonar; se añadió al README.
