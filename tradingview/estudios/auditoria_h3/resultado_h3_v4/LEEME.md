# H3 (FOMC) — ejecución ÚNICA confirmatoria

- Autorización: JARVIS, "AUTORIZACIÓN FORMAL DE EJECUCIÓN ÚNICA H3 v4" (commit de referencia ca653f3).
- Script ejecutado: `auditoria_h3/correr_h3_v4.py`, sha256 `aecde0e25d2f4033090d9a1512e449787c645de9f534af47fc24e4ab45e99645` (verificado antes de correr).
- Datos: 78 archivos Dukascopy M1 BID/ASK (39 reuniones 2018–2022). Hash combinado impreso por el script `cae9fbe71ae01baacc9f7de503bfeb36401aee7ae2e6571ef6ac244703aa3586` = registrado. `sha256_datos.txt` idéntico byte a byte a `../sha256_datos_previstos_h3.txt` (`ab91de46…`).
- Controles previos: hash del script, 78 archivos contra la lista, hash combinado, v1 y aclaraciones 1–4 con sus hashes registrados, sin cambios locales respecto de ca653f3, ninguna salida previa de H3 en disco. Todos OK.
- Ejecución: UNA sola vez, 2026-12-06 13:48:49–13:48:50 UTC, código de salida 0, stderr vacío (`ejecucion.txt`). No se repite.
- **Veredicto (escenario B, criterio v1): NO APRUEBA.** Ver `resultado_h3_v4.txt`.
- Los archivos de esta carpeta no se modifican después de la ejecución.
