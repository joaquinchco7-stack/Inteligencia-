# Registro de contaminación de datos y prohibiciones

Creado: 2026-12-06 (mandato de cierre de H3, fase 2).
Es append-only: se agregan filas, nunca se borran ni se reescriben. Las correcciones se agregan como filas nuevas con fecha.

**Regla general:** un período está "contaminado" para una pregunta si sus precios ya se miraron con resultados (no solo con controles de calidad) para esa familia de ideas o una cercana. Un período contaminado **no puede usarse como confirmación independiente**.

## 1. Qué datos se usaron y para qué

| Período | Instrumentos y fuente | Uso previo conocido | Clasificación |
|---|---|---|---|
| ≤ 1999 | — | no usado | limpio (sin datos intradía disponibles en el proyecto) |
| 2000–2015 diario | Oro (Yahoo, desde 2000), BTC (desde 2014) | `estudio_largo.py` / `tipos_crt.py` (velas diarias, CRT) | **contaminado para CRT y patrones de velas diarias** del oro; poco usado para otras ideas |
| 2003–2015 intradía | Dukascopy (FX, oro, índices) | **no usado** (las fábricas empezaron en 2016) | **el más limpio del intradía histórico.** Ojo: microestructura y spreads distintos de los actuales |
| 2016–2017 | Dukascopy H1, 12 mercados | fábricas R-F1/F2/F3 (≈ 120 M configuraciones, período de elección); XAUUSD M1 BID 2016–17: solo como referencia de rango de H4 (calidad, sin rangos ni resultados) | **contaminado** para hora × señal, break-even y barrido/giro de liquidez en H1 |
| 2018–2022 | Dukascopy H1, 12 mercados; XAUUSD M1 BID/ASK y ticks | fábricas R-F1/F2/F3 (2016–21 elección, 2022 prueba); **H3 ejecutada** (39 reuniones FOMC); auditorías D6 de calidad en ventanas CPI/NFP/FOMC, incluido el minuto de mayor rango | **contaminado.** Muestra de H3. Ventanas de evento CPI/NFP/FOMC miradas para calidad |
| 2023–2024 | Dukascopy H1; FundedNext M1 (5 activos) | fábricas (prueba a ciegas 2022–26); R-F4/F5/R-NQ (elección 2024–25); calibración D6 2024; vistas previas de JARVIS | **contaminado. No es un OOS limpio** |
| 2025–2026 | Dukascopy H1; FundedNext M1 (5 activos) | **usado como prueba a ciegas en la investigación previa** (R-F1/F2/F3 2022–26; R-F4/F5 2026); simulador ronda 3 (archivado, 2024–26) | **"Holdout cerrado" en Mission 001, pero NO limpio para el oro, los índices ni el FX que ya pasaron por las fábricas.** No sirve como confirmación independiente de ideas cercanas a esas familias |
| Desde la fecha de cada preregistro nuevo | cualquiera | — | **única confirmación realmente limpia: prospectiva** (datos que todavía no existen al registrar) |

## 2. Prohibiciones vigentes

1. No usar los resultados de H3 (ni de H1/H2/H4, archivadas) para elegir parámetros de una estrategia nueva.
2. No usar 2023–2024 como confirmación independiente de nada.
3. No abrir 2025+ para investigar, optimizar ni elegir hipótesis. Aunque ya esté parcialmente visto, abrirlo de nuevo agrava la contaminación.
4. No convertir observaciones posteriores a H3 en reglas de trading.
   - En particular: "el spread pesa más cuando R_usd es chico" es una **observación posterior, no validada**.
5. No reutilizar H3 para justificar variantes de entrada, salida, horario o riesgo alrededor de FOMC.
6. No volver a correr variaciones equivalentes de las familias de la investigación previa (`REGISTRO_INVESTIGACION_128M.md`):
   - hora × señal;
   - break-even y gestión;
   - barrido de liquidez + giro;
   - VWAP / perfil de volumen;
   - ORB;
   - gap de domingo;
   - CRT diario;
   - FVG / OB.
7. Los controles de calidad de datos (cobertura, huecos, spread, reloj) están permitidos y no cuentan como mirar resultados, siempre que no calculen señales ni retornos de una regla.

## 3. Consecuencia para Mission 002

- Discovery histórico: solo en períodos o instrumentos **no usados para esa familia de ideas** (por ejemplo, Dukascopy intradía 2003–2015).
- Validación histórica: un bloque posterior separado (por ejemplo, 2011–2015), cerrado hasta registrar la hipótesis.
- **Confirmación: prospectiva**, con datos posteriores a la fecha de preregistro y MT5 en solo lectura.

## 4. Registro de eventos (append-only)

| Fecha | Evento |
|---|---|
| 2026-12-06 | Creación. H3 ejecutada una vez sobre 2018–2022 (`fd3a3f6`) y archivada. |
