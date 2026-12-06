# Checklist de integridad previo a correr H3 (borrador)

Estado: **H3 NO AUTORIZADA TODAVÍA.** Este checklist tiene que quedar completo y aprobado por JARVIS antes de calcular cualquier señal.

| # | Verificación | Evidencia | Estado |
|---|---|---|---|
| 1 | Regla de H3 literal de la v1, sin cambios: señal 14:00–14:29, entrada a la apertura de 14:30 en contra, stop en el extremo del lado del impulso, objetivo 1R, salida 15:55 | `PREREGISTRO_H1_H5.md` (sha256 `343eeb10…`) | OK |
| 2 | Lista oficial de las 39 reuniones programadas, sin reuniones de emergencia | `auditoria_h3/fomc_2018_2022.csv` y aclaración 1 | OK |
| 3 | N = 35 (solo reuniones con conferencia) como sensibilidad separada, que no reemplaza al resultado principal | aclaraciones 1 y 3 (D.2) | OK |
| 4 | Ninguna selección retrospectiva por SEP, cambio de tasa, COVID ni conferencia | aclaración 3 (D.3) | OK |
| 5 | Datos M1 de Dukascopy completos en la ventana 13:59–15:55, BID y ASK, en 39 de 39 reuniones | `auditoria_m1/cobertura_d6_m1/` (cobertura_detallada.py `ee340a31…`) | OK |
| 6 | Sin ticks en H3 (0 de 39): regla del stop primero cuando stop y objetivo caen en el mismo minuto | aclaración 3 (D.4); auditar_m1 v2: 39 APTA CON MARCA | OK (limitación declarada) |
| 7 | Hora de NY por fecha (zoneinfo, con horario de verano), sin desfase fijo | scripts D6 | OK |
| 8 | Calibración FundedNext 2024 completa: 44 días, informe definitivo | sección 4 del informe D6 | **PENDIENTE** (preliminar con 16/44) |
| 9 | Si la calibración completa cambia la aptitud, impacto documentado | — | PENDIENTE (depende del 8) |
| 10 | Costos de la v1: spread real del minuto de entrada (ask − bid), comisión de 0,06 USD y slippage de estrés de +0,10R en el stop, todos informados por separado | aclaración 3 (D.5) | OK (definido) |
| 11 | Riesgo del 1 % y sin cambios en entradas, stops, objetivos ni horarios | v1 y aclaración 3 (D.6) | OK |
| 12 | Corrección múltiple: familia de 5 hipótesis. Si solo corre H3, se usa p < 0,01, informado como **Bonferroni conservador** y no como Holm completo | confirmación de JARVIS | OK |
| 13 | Se informan todos los eventos (también los negativos y los que no tienen operación) | aclaración 3 (D.7) | OK (definido) |
| 14 | Potencia recalculada con el N efectivo y el σ observado. Un resultado nulo no descarta efectos menores que el MDE (alrededor de 0,51R) | aclaración 3 (D.8–9) | OK (definido) |
| 15 | Script de H3 escrito y registrado con hash **antes** de correrlo, con salida de todos los eventos | — | **PENDIENTE** |
| 16 | Holdout 2025+ sin tocar: el script filtra 2018–2022 y falla si encuentra datos de 2025 o posteriores | — | PENDIENTE (en el script del 15) |
| 17 | Autorización escrita de JARVIS para ejecutar | — | **PENDIENTE** |
