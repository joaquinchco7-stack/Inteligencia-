# Checklist de integridad previo a correr H3

Estado: **H3 NO AUTORIZADA TODAVÍA.** Puntos 1–16 en OK. Falta solo el 17: autorización escrita de JARVIS. No se calculó ninguna señal de H3.

| # | Verificación | Evidencia | Estado |
|---|---|---|---|
| 1 | Regla de H3 literal de la v1, sin cambios: señal 14:00–14:29, entrada a la apertura de 14:30 en contra, stop en el extremo del lado del impulso, objetivo 1R, salida 15:55 | `PREREGISTRO_H1_H5.md` (sha256 `343eeb10…`) | OK |
| 2 | Lista oficial de las 39 reuniones programadas, sin reuniones de emergencia | `auditoria_h3/fomc_2018_2022.csv` y aclaración 1 | OK |
| 3 | N = 35 (solo reuniones con conferencia) como sensibilidad separada, que no reemplaza al resultado principal | aclaraciones 1 y 3 (D.2) | OK |
| 4 | Ninguna selección retrospectiva por SEP, cambio de tasa, COVID ni conferencia | aclaración 3 (D.3) | OK |
| 5 | Datos M1 de Dukascopy completos en la ventana 13:59–15:55, BID y ASK, en 39 de 39 reuniones | `auditoria_m1/cobertura_d6_m1/` (cobertura_detallada.py `ee340a31…`) | OK |
| 6 | Sin ticks en H3 (0 de 39): regla del stop primero cuando stop y objetivo caen en el mismo minuto | aclaración 3 (D.4); auditar_m1 v2: 39 APTA CON MARCA | OK (limitación declarada) |
| 7 | Hora de NY por fecha (zoneinfo, con horario de verano), sin desfase fijo | scripts D6 | OK |
| 8 | Calibración FundedNext 2024 completa: 44 días, informe definitivo | sección 4.2 del informe D6; `auditoria_m1/cobertura_d6_m1/calibracion_44dias/` | OK (44/44; reloj 44/44 incl. NY+7) |
| 9 | Si la calibración completa cambia la aptitud, impacto documentado | sección 4.2 "Impacto respecto del preliminar" | OK: coincidencia ±0,15 baja a 73 % por un desplazamiento de nivel casi constante (jul–dic); no cambia la aptitud; H3 se mide dentro de un solo feed |
| 10 | Costos: ejecución BID/ASK (spread incluido una sola vez), comisión 0,06 USD/oz ida y vuelta sobre la cantidad del 1 %, escenarios de slippage A/B/C1/C2; veredicto en B (costo v1); descomposición bruto MID − spread − hueco = ejecutable | aclaración 4 (B, C); `test_correr_h3_v2.py` 29/29 | OK (escenario del veredicto pendiente de confirmación) |
| 11 | Riesgo del 1 % y sin cambios en entradas, stops, objetivos ni horarios | v1 y aclaración 3 (D.6) | OK |
| 12 | Corrección múltiple: familia de 5 hipótesis. Si solo corre H3, se usa p < 0,01, informado como **Bonferroni conservador** y no como Holm completo | confirmación de JARVIS | OK |
| 13 | Se informan todos los eventos (también los negativos y los que no tienen operación) | aclaración 3 (D.7) | OK (definido) |
| 14 | Potencia recalculada con el N efectivo y el σ observado. Un resultado nulo no descarta efectos menores que el MDE (alrededor de 0,51R) | aclaración 3 (D.8–9) | OK (definido) |
| 15 | Script de H3 escrito y registrado con hash **antes** de correrlo, con salida de todos los eventos | **`auditoria_h3/correr_h3_v3.py` sha256 `f5117566…`** (v1 `5a120bd3…` y v2 `4e4183be…` archivadas intactas; v2 nunca ejecutada); NO TRADE = 0R en el denominador de 39; `test_correr_h3_v3.py` 32/32 | OK (solo probado con precios sintéticos) |
| 16 | Holdout 2025+ sin tocar: el script falla con cualquier fecha fuera de 2018–2022 | `correr_h3_v2.py`, `control_holdout` (prueba unitaria: corta con 2017-12-31, 2023-01-02 y 2025-01-02, y antes de abrir un archivo de 2025) | OK |
| 18 | Supuestos de la permutación por inversión de signo (simetría bajo H0, independencia) documentados; p original y Bonferroni conservador α = 0,01; DSR complementario | aclaración 4 (D); docstring de `correr_h3_v2.py` | OK |
| 17 | Autorización escrita de JARVIS para ejecutar el script una vez | Autorización formal de JARVIS para v2 (`4e4183be…`), recibida; **no se usó** porque v2 no cumplía su punto 2. Falta autorización para v3 (`f5117566…`) | **PENDIENTE** |
