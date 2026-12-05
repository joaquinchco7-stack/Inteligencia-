# Aclaración 1 al preregistro H1–H5 (no reemplaza a la versión 1)

Fecha: 2026-12-05. **Escrita antes de cargar cualquier precio de 2018–2022.** La versión 1 (`PREREGISTRO_H1_H5.md`, sha256 `343eeb10…167736d`) queda intacta y sigue siendo la referencia. Este archivo solo fija detalles operativos que la versión 1 dejaba abiertos y que aparecieron en las auditorías de fuentes (no en resultados). No agrega filtros, no cambia umbrales, stops, objetivos ni horarios.

## A. H3 — qué reuniones entran
- La regla de la v1 no excluye reuniones sin conferencia. **Análisis principal: las 39 reuniones programadas 2018–2022**, con la regla tal como está escrita (señal 14:00–14:29, entrada 14:30, salida 15:55).
- **Sensibilidad informada, no usada para aprobar:** solo las 35 reuniones con conferencia (quedan fuera 2018-01-31, 2018-05-02, 2018-08-01, 2018-11-08).
- Excluidas (no programadas, lista cerrada): 2019-10-11 (comunicado de la llamada del 4-oct), 2020-03-03, 2020-03-15, 2020-03-19, 2020-03-23, 2020-03-31, 2020-08-27. Las reuniones del 17–18 de marzo de 2020 se cancelaron.
- Se informan desgloses descriptivos (no filtros): con/sin proyecciones (SEP), con/sin cambio de tasa, 2020, reuniones en jueves (2018-11-08, 2020-11-05).
- Lista oficial en `auditoria_h3/fomc_2018_2022.csv`.

## B. H1, H2, H4 — de dónde sale la sorpresa
- **Consenso = el pronóstico de Forex Factory tal como figuraba en el momento del dato.** La auditoría de 30 eventos mostró que FF actualiza el pronóstico durante la semana y que el valor guardado hoy coincide con el que se veía el día del dato (8/8 chequeos). No se reconstruye ningún consenso.
- **Actual:** el valor de FF. Si FF corrigió el dato después (caso conocido: NFP mayo 2020, −20.500K en la publicación, hoy −20.537K), se usa el valor de la **primera publicación** cuando esté documentado en un snapshot del día; cada caso se lista.
- **CPI:** se usa la fila "CPI m/m" (general). Nunca se filtra por la etiqueta de impacto de FF (en 2020 el CPI m/m figuraba como impacto "medio").
- **Horario:** 08:30 NY fijo para CPI y NFP, sin importar la hora que muestre FF (FF tiene errores de horario en semanas de cambio de horario, p. ej. CPI y/y 2021-03-10 y 2022-03-10).
- Los 3 eventos de la muestra auditada sin verificación del día del dato (NFP 2019-04-05, 2019-12-06, 2020-06-05) se usan igual y se marcan; se informa el resultado con y sin ellos.

## C. Lo que NO cambia
Umbrales, señales, stops, objetivos, horarios de salida, sensibilidades, criterio de aprobación, Holm–Bonferroni, período 2018–2022, holdout 2025+ cerrado, riesgo 1 %.
