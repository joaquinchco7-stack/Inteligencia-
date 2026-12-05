# Registro formal — investigación previa (~128 millones de configuraciones)

Estado: **INVESTIGADO · SIN VENTAJA DEMOSTRADA**. Registro cerrado el 2026-12-05.
Este registro es independiente de los 17 intentos de JARVIS (familias A, B, C, C2), que se conservan aparte.
Regla: **no volver a correr variaciones equivalentes** de estas familias sin una hipótesis nueva, escrita y justificada antes de mirar datos.

Todo el código y los resultados están en `tradingview/estudios/` (rama `claude/intelligent-thompson-n22443`).

## Resumen de pruebas

| ID | Fábrica | Configuraciones | Datos | Elegir con | Prueba a ciegas | Resultado en la prueba a ciegas |
|---|---|---:|---|---|---|---|
| R-F1 | `fabrica.py` — hora × señal × stop ATR × RR × salida × filtro | 13.934.592 | H1 Dukascopy BID, 12 mercados, 2016–2026 | 2016–21 | 2022–26 | Lo que parecía persistir (t ≥ 3 → +0,09R) venía de las horas de rollover (16–18 NY, spread ancho). Sin ellas: t ≥ 3 → −0,003R, 50 % positivas. **Sin ventaja.** |
| R-F2 | `fabrica_be.py` — varios TP + break-even | 48.081.600 | H1, 12 mercados, 2016–2026 | 2016–21 | 2022–26 | Promedio −0,059R (A) / −0,10R (B). Acierto ≥ 80 % → 73 % en la prueba, Ø −0,04 / −0,08. Único sobreviviente: vender EURUSD/GBPUSD/AUDUSD/USDCAD a las 15:00 NY, ~+0,013R (≈1 pip), demasiado chico para operar. |
| R-F3 | `fabrica_liq.py` — barrido de liquidez + giro (Londres/NY) | 57.697.920 | H1, 12 mercados, 2016–2026 | 2016–21 | 2022–26 | Promedio −0,088 / −0,141. t ≥ 3 → −0,027 / −0,069. 0 de 599 entradas positivas. 16 reglas robustas en ≥ 4 mercados: todas negativas. |
| R-NQ | `nq_barrido_londres.py` — barrido de Londres + ruptura del alto/bajo de giro, stop fijo grande y RR < 1 | 9.984 | M1 FundedNext NDX100 2024–26 | — (exploratorio) | — | Regla original 1:1: +0,044R, t = 0,7. Lo mejor (t ≈ 2) está dentro de lo esperable por azar con 10.000 pruebas. |
| R-F4 | `fabrica4_m1.py` — stop fijo en puntos + break-even rápido (+1…+20 pts), 334 entradas × 4.860 manejos | 8.116.200 | M1 FundedNext: NDX100, GER30, XAUUSD, EURUSD, GBPUSD, 2024–26 | 2024–25 | 2026 | El BE no cambia la expectativa (sin BE −0,058R; BE +1,4 pts −0,058R). Las 15 mejores por activo en 2026: entre −0,10R y +0,002R. 6 reglas ganan en ≥ 3 activos: −0,010R en 2026. |
| R-F5 | `fabrica5_vwap_perfil.py` — VWAP, bandas, perfil de volumen (POC/VAH/VAL, regla 80 %), barrido + FVG/OB ± POC, zona de ruido (Zarattini 2024), momento intradía (Gao 2018) | 32.704 | M1 FundedNext, 5 activos, 2024–26 | 2024–25 | 2026 | Promedios en 2026 entre −0,026R y −0,078R. Mejores 12 por activo: −0,13R a +0,07R. La regla del 80 % llega al otro extremo 30–45 % de las veces. |
| **Total** | | **≈ 127.900.000** | | | | **Ninguna familia con ventaja confirmada** |

(El análisis `resultado_fabrica_sin_rollover.txt` es una relectura de R-F1, no son pruebas nuevas.)

## Costos usados
- H1 (R-F1/F2/F3): spread + comisión fijos de FundedNext por mercado (p. ej. oro 0,40 USD, EURUSD 0,7 pips ida y vuelta).
- M1 (R-NQ/F4/F5): **spread real del minuto de entrada** (columna SPREAD del export MT5 de FundedNext) **+ comisión** de ~6 USD por lote en divisas y oro (0,6 pips / 0,06 USD). Índices sin comisión.
- No se modelaron: swap (las operaciones cierran en el día), slippage adicional al spread, rechazos de órdenes. **Limitación declarada.**

## Reglas de simulación (conservadoras)
- Stop y objetivo en la misma vela → stop. Hueco más allá del stop → sale a la apertura real.
- Break-even: se activa el minuto/vela **siguiente** y siempre queda por debajo del gatillo. Un error que lo ponía por encima se detectó y se corrigió antes de reportar (inflaba el acierto al 100 %).
- Validado contra simulaciones lentas, vela por vela: 0 diferencias.

## Criterio de selección
Se elige **solo** con el período de entrenamiento (t-stat, Ø neto, acierto, muestra mínima) y recién después se mira la prueba a ciegas. Robustez estilo StrategyQuant: la misma regla con t ≥ 2 en varios mercados a la vez.

## Limitaciones estadísticas
1. **Pruebas múltiples**: con ~128M configuraciones muy correlacionadas, aparecen miles de "ganadoras" por azar. La prueba a ciegas es lo único que las separa.
2. **Muestra M1 corta**: 2024–26 (≈ 750 días). La prueba a ciegas de 2026 tiene ~100–240 operaciones por estrategia: el error estándar es ~±0,07–0,10R. Efectos chicos (≤ 0,05R) **no se pueden ni confirmar ni descartar** con esos datos.
3. **Régimen**: 2024–25 fue alcista fuerte en índices y oro. Las reglas "compra el retroceso" ganaban por la suba, no por la entrada.
4. **Volumen**: el volumen de MT5 en CFD es de ticks (cambios de precio), no de contratos. Las familias de volumen quedaron probadas solo con esa aproximación.
5. Datos H1 de Dukascopy (BID) y M1 de FundedNext no son idénticos al precio ejecutable.

## Familias que se dan por investigadas (no repetir sin hipótesis nueva)
Hora fija y sesiones · rupturas de rango (Asia, Londres, apertura NY) · barridos de liquidez (Asia/Londres/día/semana/últimas velas) con BOS/CHoCH, FVG y OB · stops (ATR, fijos, estructurales) · RR de 0,2 a 5 · TP parciales y break-even en todas sus formas · filtros de tendencia, día de la semana y volatilidad · VWAP y bandas · perfil de volumen del día anterior (POC/VA, regla del 80 %) · zona de ruido + VWAP · momento intradía (primera media hora → última).
