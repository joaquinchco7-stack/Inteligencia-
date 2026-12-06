# Cobertura detallada Dukascopy M1 — corrida con M1 completo (sin calibración)

- Script: `auditoria_m1/cobertura_detallada.py`, sha256 `ee340a31406b175e9f0017833cd071b5ead493862668be952eb2e2fbf8a9603c` (registrado en `REGISTRO_PREREGISTROS.txt` antes de esta corrida).
- Fecha: 2026-12-06 02:46 UTC. M1 Dukascopy: 314 de 314 archivos (157 días de evento, BID y ASK).
- La sección 8 (calibración FundedNext 2024) está vacía a propósito: se corrió con una carpeta de calibración vacía porque esa descarga sigue en curso. Se vuelve a correr completo cuando termine.
- Ticks: descarga parcial (limitación declarada); se informan aparte de M1.
- Una corrida anterior (2026-12-05 22:36 UTC) se hizo con M1 incompleto (61 archivos de 2021–22 sin bajar, por un error en el conteo de archivos) y marcaba esos eventos como DESCARTADO por falta de archivo. Es inválida, no se usa y no está en el repo.
- No se calculó ninguna señal, entrada ni resultado. H1–H4 siguen bloqueadas.
