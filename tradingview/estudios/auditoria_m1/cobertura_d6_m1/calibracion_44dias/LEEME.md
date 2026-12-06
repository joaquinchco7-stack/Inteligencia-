# Calibración Dukascopy vs FundedNext 2024 — DEFINITIVA (44 de 44 días, 88 archivos BID/ASK)

Mismos scripts registrados, sin cambios: `cobertura_detallada.py` (sha256 `ee340a31…`) y `auditar_m1.py` v2 (sha256 `23c9872a…`).
Las secciones 1–7 de `resultado_cobertura_detallada_cal44.txt` son idénticas a la corrida de `../resultado_cobertura_detallada_m1.txt`; solo cambia la sección 8 (calibración).
Reemplaza a `../preliminar_calibracion_16dias/` (que se conserva).

`diagnostico_sesgo_nivel/`: diagnóstico DESCRIPTIVO posterior, NO registrado, escrito al ver que la coincidencia ±0,15 cae desde julio de 2024.
Mide la diferencia con signo FundedNext − Dukascopy (BID y MID) por día. Solo lee 2024. No toca 2018–22, ni hipótesis, ni cambia ningún criterio.
