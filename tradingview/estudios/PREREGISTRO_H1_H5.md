# Preregistro — hipótesis H1 a H5 (versión 1, congelada)

Fecha de congelado: 2026-12-05. Autor: Claude. **Ningún dato de precio alrededor de noticias fue mirado para escribir esto.**
El hash SHA-256 de este archivo queda anotado en `REGISTRO_PREREGISTROS.txt`. Cualquier cambio posterior crea una versión 2 con su propio hash y se informa como desvío; la versión 1 no se borra.

## Reglas comunes a todas
- **Unidad estadística: el evento** (un dato publicado = una observación). Nunca la vela ni el minuto.
- Período de investigación: **2018-01 → 2022-12**. 2023–24 queda como verificación secundaria (ya contaminada por vistas previas de JARVIS, se informa aparte). **2025 en adelante: cerrado.**
- Activo principal: **XAUUSD** (M1). Secundario, solo como chequeo de signo: EURUSD.
- Costos: spread real del minuto de entrada si existe; si no, spread de estrés = **3× el spread mediano del activo** en los minutos de noticia + comisión 0,06 USD (oro). Slippage de estrés en el stop: +0,10R.
- Una sola especificación principal por familia. Las sensibilidades (abajo) se informan **todas**, sin elegir la mejor.
- Corrección de pruebas múltiples: **Holm-Bonferroni sobre las 5 hipótesis principales** (α familiar 0,05).
- Criterio de aprobación (todos a la vez): expectativa neta **≥ +0,05R**, t ≥ 3 (o p de permutación con Holm < 0,05 si N < 100), Deflated Sharpe > 0,95 con el conteo total de pruebas, positiva en ≥ 2 de 3 subperíodos (2018–19, 2020, 2021–22), sigue positiva sin las 5 mejores operaciones.
- Si no hay fuente confiable de consenso **anterior al dato**, H1, H2 y H4 se declaran **NO TESTEABLES** y no se corren con un consenso reconstruido.

## H1 — CPI: continuación del primer impulso cuando la sorpresa es grande
- Evento: CPI de EE. UU. (BLS), 08:30 NY. Sorpresa = actual − consenso del **CPI m/m general**, primera publicación.
- Condición: |sorpresa| ≥ 0,1 pp.
- Señal: dirección del oro entre 08:30 y 08:35 (cierre 08:34 vs. apertura 08:30). Entrada a la apertura de 08:35 a favor de esa dirección.
- Stop: extremo opuesto del rango 08:30–08:34. Objetivo 1R. Salida forzada 10:30 NY.
- Métrica principal: R neto medio por evento. Nula: media ≤ 0.
- Sensibilidades informadas (no elegidas): umbral 0,0 y 0,2 pp; salida 09:30 / 12:00; objetivo 0,5R.

## H2 — NFP: la misma estructura que H1
- Evento: Empleo no agrícola (BLS), 08:30 NY. Sorpresa = actual − consenso de **nóminas** (miles), primera publicación.
- Condición: |sorpresa| ≥ 50 mil.
- Señal, entrada, stop, objetivo, salida y sensibilidades: idénticos a H1 (umbrales 0 y 100 mil).

## H3 — FOMC: reversión del primer impulso durante la conferencia
- Evento: comunicado FOMC programado (Reserva Federal), 14:00 NY. Sin consenso: **testeable con fuentes oficiales solamente.**
- Señal: dirección del oro entre 14:00 y 14:29.
- Entrada a la apertura de 14:30 **en contra** de esa dirección.
- Stop: extremo del rango 14:00–14:29 del lado del impulso. Objetivo 1R. Salida forzada 15:55.
- Excluye reuniones de emergencia no programadas (se listan aparte).
- Sensibilidades: entrada 14:45; objetivo 0,5R.

## H4 — Compresión previa al dato
- Eventos: CPI y NFP juntos (aumenta N).
- Compresión = rango 07:30–08:29 menor que la mediana de los 20 eventos anteriores del mismo tipo (solo pasado, sin mirar adelante).
- Condición: compresión **y** |sorpresa| sobre el umbral de H1/H2.
- Entrada: cuando el precio cruza el extremo del rango previo en el sentido que implica la sorpresa (CPI/NFP más alto → dólar arriba → **venta de oro**). Si en 60 min no cruza, no hay operación.
- Stop: el otro extremo del rango previo. Objetivo 1R. Salida 10:30.
- Contraste principal: R neto de eventos con compresión **vs.** sin compresión (diferencia de medias, permutación).

## H5 — Order flow GC: absorción en extremos de sesión (CONDICIONADA a datos)
- Solo se corre si el informe de viabilidad aprueba un proveedor y el presupuesto se autoriza.
- Datos: operaciones de GC (contrato principal, roll por volumen) con lado del agresor.
- Absorción en 5 min = volumen agresor en contra del extremo ≥ percentil 90 de los 20 días anteriores **y** avance del precio ≤ 0,25 × ATR(5 min, 20 días).
- Evento: absorción en un nuevo máximo o mínimo de la sesión de NY (09:30–16:00).
- Entrada: siguiente barra de 5 min, en contra del extremo. Stop: 1 tick más allá del extremo. Objetivo 1R. Salida máxima 60 min.
- Ejecución estimada en XAUUSD con el mismo reloj (con un retardo de 1 minuto de estrés).

## Experimento de información incremental (A/B/C/D)
- Mismo set de eventos y misma regla base de entrada/salida (H1/H2 sin filtro de sorpresa).
- **A**: solo precio y volumen de ticks. **B**: A + sorpresa macro. **C**: A + order flow. **D**: A + B + C.
- Modelo: regresión logística de "objetivo antes que stop" con validación temporal (ventana expansiva, sin barajar). Métrica: log-loss y R neto fuera de muestra.
- Cada capa vale solo si mejora a la anterior con un intervalo de confianza por bootstrap de bloques que **no incluya 0**.
- C y D solo si H5 tiene datos aprobados.
