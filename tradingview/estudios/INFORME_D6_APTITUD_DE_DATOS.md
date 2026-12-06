# Informe D6 — aptitud de datos (Mission 001, JARVIS ronda 5)

Estado: **DEFINITIVO** (pendiente de revisión de JARVIS).
- Secciones 1, 2 y 3: cerradas.
- Sección 4: **definitiva** (calibración FundedNext 2024 completa, 44 de 44 días).
- Sección 5: matriz por hipótesis.
H1–H4 siguen **BLOQUEADAS**: no se calculó ninguna señal de precio, entrada ni resultado.

## 1. Consenso Forex Factory (FF)

Fuentes:
- `auditoria_consenso/cobertura_sesgo_potencia.py` → `auditoria_consenso/resultado_cobertura_sesgo_potencia.txt`
- Datos: `auditoria_consenso/evidencia_consenso_120_eventos.csv`

### 1.1 Cobertura por año y tipo

Cada celda es VERIFICADO / DISCREPANCIA / FALTANTE.

| Año | CPI | NFP | Total | % verificado |
|---|---|---|---|---|
| 2018 | 8/0/4 | 5/3/4 | 13/3/8 | 54 % |
| 2019 | 3/0/9 | 1/2/9 | 4/2/18 | 17 % |
| 2020 | 7/1/4 | 3/5/4 | 10/6/8 | 42 % |
| 2021 | 11/0/1 | 10/2/0 | 21/2/1 | 88 % |
| 2022 | 12/0/0 | 11/1/0 | 23/1/0 | 96 % |
| **Total** | **41/1/18** | **30/13/17** | **71/14/35** | 59 % |

Los 14 eventos con DISCREPANCIA quedan fuera del análisis principal. Los 35 FALTANTES siguen faltantes: no se reconstruye ningún pronóstico.

### 1.2 Sesgo de selección

Esta comparación no usa precios. Para los excluidos, la sorpresa se calcula con el pronóstico de FF de hoy, solo para describirlos; nunca entra al análisis.

- **Tiempo: la exclusión NO es aleatoria.**
  - Excluidos por año: 2018 11, 2019 20, 2020 14, 2021 3, 2022 1.
  - 2019 queda casi vacío (4 de 24) y la muestra verificada se concentra en 2021–22, años de inflación alta.
  - Cualquier resultado hablaría sobre todo de ese régimen.
- **Tipo:** se excluyen más NFP que CPI (30 de 60 contra 19 de 60). Fisher p = 0,063.
- **Tamaño de la sorpresa:**
  - CPI: sin diferencia. El 68 % supera el umbral en ambos grupos; Mann-Whitney p = 0,19.
  - NFP: los verificados tienen sorpresas algo mayores. Mediana 86K contra 62K; superan el umbral el 77 % contra el 57 %. Mann-Whitney p = 0,055, Fisher p = 0,17.
  - No es significativo, pero se declara como sesgo posible.

### 1.3 Comparabilidad FF – ALFRED

| Serie | FF | ALFRED (vintage del día del dato) |
|---|---|---|
| CPI | "CPI m/m": IPC-U, todos los ítems, desestacionalizado, variación mensual redondeada a 0,1 | CPIAUCSL: el mismo índice. La variación se calcula entre dos meses del mismo vintage y se redondea a 0,1 |
| NFP | "Non-Farm Employment Change": nóminas no agrícolas totales, desestacionalizadas, cambio mensual en miles | PAYEMS: el mismo nivel; cambio = nivel(t) − nivel(t−1) del mismo vintage |

- **Coincidencia empírica: 117 de 120 exactas.**
  - 2 difieren solo en formato: "0,0 %" contra "−0,0 %".
  - 1 es una diferencia real: NFP 2020-05-08, −20.500K en la primera publicación contra −20.537K en FF. Ese evento ya está excluido por DISCREPANCIA.
- **Riesgo de redondeo:** en 7 CPI la variación sin redondear queda a menos de 0,005 pp de un borde de redondeo; 6 de ellos son VERIFICADOS. Se usa el valor publicado, igual que FF.

### 1.4 N efectivo y potencia

Cuenta solo eventos VERIFICADOS con |sorpresa| ≥ el umbral de la v1. No usa precios.

| Hipótesis | N con señal | 2018–19 | 2020 | 2021–22 | MDE 80 % (α=0,01) | Potencia para +0,05R / +0,10R / +0,20R |
|---|---|---|---|---|---|---|
| H1 (CPI) | 28 | 5 | 6 | 17 | 0,60R | 2 % / 4 % / 10 % |
| H2 (NFP) | 23 | 2 | 2 | 19 | 0,66R | 2 % / 3 % / 9 % |
| H3 (FOMC) | 39* | — | — | — | 0,51R | 2 % / 4 % / 14 % |

\* Pendiente de la cobertura de Dukascopy.

- **Supuestos del cálculo:** σ = 1,0R por operación (supuesto, no medido), aproximación normal, una cola. α = 0,01 es el escalón más exigente de Holm con 5 hipótesis.
- **Hallazgo crítico — H1 y H2 no pueden aprobar el criterio de la v1, sea cual sea su resultado.**
  - El criterio exige ser positiva en ≥ 2 de 3 subperíodos.
  - Por la aclaración 2, un subperíodo con menos de 10 operaciones cuenta como no positivo.
  - H1 tiene 5 y 6 operaciones en 2018–19 y 2020; H2 tiene 2 y 2. Solo les queda 2021–22.
  - Correrlas igual solo serviría como análisis descriptivo, no para aprobar.
- **H4: referencia de 20 eventos anteriores válidos.**
  - (a) Si "válido" significa "con datos de precio": 44 eventos con señal (CPI 23, NFP 21), todos de 2020–22, porque no hay datos anteriores a 2018.
  - (b) Si significa "VERIFICADO": 25 eventos (CPI 17, NFP 8), solo de 2021–22.
  - El contraste "con compresión" contra "sin compresión" necesita una diferencia de alrededor de 1,0R (N = 40) para detectarse con 80 % de potencia.
  - Bajar 2016–17 de Dukascopy, solo como referencia del rango previo, recuperaría eventos de 2018–19 en la lectura (a). **Lo decide JARVIS.**
- **Lectura:** solo un efecto muy grande sería detectable.
  - Un borde real de +0,05–0,10R tendría menos de 5 % de potencia.
  - Un resultado no significativo no prueba que no haya borde.
  - Uno significativo con N chico probablemente esté inflado (maldición del ganador).

## 2. Simulador v2 (referencia vigente: solo 2024)

Fuentes: `auditoria_simulador_v2.py`, `auditoria_simulador_v2_paquete.py` → `resultado_auditoria_simulador_v2_paquete.txt`.

**Versión anterior archivada:** `archivo/ronda3_no_valido_para_calibracion/`, con su `LEEME.md`. Usaba 2024–26; 2025+ es período cerrado. Sus conclusiones (S3, "10–15 % de evaluaciones mueren por un salto") **no se reutilizan**.

### 2.1 Hashes (sha256)

| Elemento | Hash |
|---|---|
| `auditoria_simulador_v2.py` | `21f1049e8ca1947842ccb2695de78245803f430a81cf839ab410fd4333020538` |
| `simulador_fondeo_v2.py` | `97f18738647fe7eb64b14ef8e999f02c9f6d33d109488c2c418ef5fc1dc438d5` |
| `fabrica4_m1.py` (cargador) | `22c5782b233d4f98a9161bc3d64ccc8f7833b7bc60a0762a305988625099c299` |
| `XAUUSD.zip` (export MT5 FundedNext M1, completo) | `23d795cf7ab379b03bfc7f9e008b293e172973e8a5b6dfb85544911685712305` |
| Subconjunto 2024 tal como lo lee el script (258 días) | `4b8c3cef1f13991ed4e731b847ddd1ab4e333c5a999d21bebef732382267820b` |

### 2.2 Parámetros y supuestos

- **Días:** 24 de CPI/NFP de 2024 y 8 de FOMC.
- **Entradas mecánicas, sin señal:** compra y venta, con stops fijos de 2, 3, 4, 6, 8, 12, 16 y 20 USD.
- **Ventanas de exposición:** H1/H2 de 08:35 a 10:30 NY; H3 de 14:30 a 15:55 NY.
- **Activación del stop:** el de compra se activa por el BID; el de venta, por el ASK (máximo + spread).
- **Hueco:** si el minuto abre más allá del stop, se ejecuta a la apertura.
- **Denominador:** stops activados.
- **Spread de entrada:** se informa aparte, sin sumarlo dos veces.
- **Simulador:**
  - riesgo 1 %, pérdida diaria máxima 5 %, pérdida máxima 10 %;
  - metas 8 % y 5 %, mínimo de 5 días;
  - costo 0,02R por operación, 1 operación por evento;
  - 10.000 trayectorias con semilla 1.
- **Reloj:** el cargador supone servidor = NY+6 hasta el 2024-07-07 y NY+7 después. Se verifica en la sección 4.

### 2.3 Distribución del slippage y extremos

| Ventana | Stops activados | Días | Con hueco | Media | p99 | Máx |
|---|---|---|---|---|---|---|
| H1/H2 | 224 | 24 | 0 (0 %) | 0R | 0R | 0R |
| H3 | 77 | 8 | 0 (0 %) | 0R | 0R | 0R |

- Cero eventos por encima de 0R, 0,1R, 0,5R, 1R, 2R o 4R.
- **Cotas superiores al 95 % con cero observados:**
  - 1,0 % por stop, si los stops fueran independientes;
  - **9,4 % por día**, que es la cota relevante, porque los stops de un mismo día no son independientes.
- **Spread de entrada (es costo, no slippage):**
  - H1/H2: mediana 0,150 USD, máximo 0,240;
  - H3: mediana 0,185 USD, máximo 0,240.
- **Reloj:** el minuto de mayor rango coincide con el minuto del dato en 31 de 32 días; el restante está desfasado 2 minutos.

### 2.4 Error de calibración

1. **Muestreo:** el bootstrap por día da un intervalo degenerado en 0, porque no hubo ningún hueco. El bootstrap no puede medir una cola que no apareció en la muestra.
2. **Modelo contra lo medido:**
   - S1 supone una media de 0,080R y lo medido es 0: S1 sobreestima.
   - S3 supone 2,5 % de saltos y lo medido es 0 %, pero con 32 días no se pueden descartar frecuencias de hasta 1 % por stop ni de hasta 9 % por día.
3. **Resolución:** M1 no ve el slippage dentro del minuto, así que el 0 es una cota inferior. Para el valor real hace falta el historial de órdenes de la cuenta: precio pedido contra precio ejecutado.
4. **Monte Carlo:** el error estándar es de 0,5 pp por probabilidad. Las diferencias de menos de 1 pp no son señal.
5. **Reloj:** el desfase del cargador es un supuesto y se verifica en la sección 4.

### 2.5 Probabilidades (B y C): informativas, no son evidencia de ventaja (A)

Las expectativas de +0,03R y +0,05R son **supuestos**: ninguna hipótesis se corrió.

| Expectativa neta supuesta | Perfil | Aprueba (S0) | Aprueba (cola 2024) | Rompe pérdida máxima (cola 2024) | Rompe pérdida diaria |
|---|---|---|---|---|---|
| +0,03R | +0,5/−1 | 67,7 % | 68,4 % | 31,6 % | 0 % |
| +0,03R | +1/−1 | 52,2 % | 52,1 % | 47,9 % | 0 % |
| +0,03R | +2/−1 | 42,0 % | 42,5 % | 57,5 % | 0 % |
| +0,05R | +0,5/−1 | 83,0 % | 83,2 % | 16,8 % | 0 % |
| +0,05R | +1/−1 | 62,2 % | 62,6 % | 37,4 % | 0 % |
| +0,05R | +2/−1 | 47,7 % | 47,4 % | 52,6 % | 0 % |

### 2.6 Limitaciones conocidas

- Solo 32 días.
- No hay ningún hueco observado, así que no hay estimación de la cola.
- M1 no ve el slippage de ejecución dentro del minuto.
- σ, la expectativa y el perfil del simulador son supuestos.
- El reloj del cargador está pendiente de verificación.
- 2024 es período de verificación secundaria, ya contaminado.

## 3. Cobertura de Dukascopy M1 (fuente principal)

Fuentes:
- `auditoria_m1/cobertura_detallada.py`, sha256 `ee340a31…603c`, registrado antes de la corrida.
- Salida en `auditoria_m1/cobertura_d6_m1/`: `resultado_cobertura_detallada_m1.txt`, `cobertura_por_evento.csv` y `cobertura_por_minuto.csv`.
- `auditoria_m1/auditar_m1.py` v2, sha256 `23c9872a…`.
- Datos: 314 de 314 archivos M1 (157 días de evento, BID y ASK por separado). Sin interpolación y sin rellenar con HistData.

### 3.1 Por año

Todos los días de evento tienen archivo BID y ASK, en todos los años de 2018 a 2022.

### 3.2 Por hipótesis y ventana crítica

Ventanas críticas, en hora de Nueva York:

| Hipótesis | Ventana crítica | Ventana completa |
|---|---|---|
| H1/H2 | 08:29–08:36 | hasta 10:30 |
| H4 | 07:30–08:36 | hasta 10:30 |
| H3 | 13:59–14:31 | hasta 15:55 |

Estados de cada evento:
- **COMPLETO:** sin minutos faltantes.
- **INCOMPLETO:** la ventana crítica está completa y faltan 5 minutos o menos fuera de ella.
- **DESCARTADO:** falta el archivo, falta algún minuto de la ventana crítica, faltan más de 5 minutos fuera de ella, o el ask queda por debajo del bid.

| Hipótesis | Todos los eventos (C / I / D) | Solo VERIFICADOS (C / I / D) |
|---|---|---|
| H1 CPI | 59 / 0 / 1 | **41 / 0 / 0** |
| H2 NFP | 59 / 0 / 1 | **29 / 0 / 1** |
| H4 | 118 / 0 / 2 | **70 / 0 / 1** |
| H3 FOMC | **39 / 0 / 0** | no aplica |

### 3.3 Minutos faltantes entre 08:29 y 08:35 ET

Solo dos eventos. En los dos faltan BID y ASK en los 7 minutos: son minutos de relleno, con volumen 0 y precio plano.

| Evento | Clase FF | Efecto |
|---|---|---|
| CPI 2020-04-10 | FALTANTE | Ya estaba excluido; no cambia nada. |
| NFP 2021-04-02 | VERIFICADO | Se pierde. Tenía señal: 916K contra 652K. **El N efectivo de H2 baja de 23 a 22; el de 2021–22, de 19 a 18.** |

Toda la ventana crítica de H4 (07:30–08:36) falta en esos mismos dos días, así que H4 también los pierde.

### 3.4 BID y ASK por separado

- Sin minutos ausentes, sin registro, en ningún lado.
- Hay minutos de relleno (volumen 0) en la misma cantidad en BID y en ASK: 121 en H1, 121 en H2, 360 en H4 y 0 en H3. Vienen de los dos días de 3.3.
- Ask ≥ bid en todos los minutos de las ventanas críticas.

### 3.5 Por minuto

- CPI/NFP: los minutos −1 a +119 tienen dato real en 118 de 120 eventos, tanto en BID como en ASK.
- FOMC: 39 de 39 en todos los minutos.
- Detalle minuto a minuto: `cobertura_por_minuto.csv`.

### 3.6 Ticks (separados de M1)

Solo hay ventana crítica con ticks completos en 4 eventos de H1, 5 de H2 y 6 de H4. H3 no tiene ninguno.

- Con M1 alcanza para la cobertura de las ventanas.
- No alcanza para saber el orden del stop y el objetivo dentro de un mismo minuto. Se aplica la regla conservadora de la auditoría v2: si los dos caen en el mismo minuto, cuenta el stop (estado "APTA CON MARCA").
- En `auditar_m1.py` v2:
  - CPI: 3 APTA, 56 APTA CON MARCA, 1 NO APTA.
  - NFP: 3 APTA, 56 APTA CON MARCA, 1 NO APTA.
  - FOMC: 0 APTA, 39 APTA CON MARCA.
- En los 6 eventos con ticks del minuto del dato:
  - el mayor salto entre ticks consecutivos tiene una mediana de 3,18 USD y un máximo de 4,62;
  - el mayor spread por tick tiene una mediana de 1,07 USD.

### 3.7 Spreads y reloj

- **Spread mediano por año:** 0,23 (2018), 0,30 (2019), 0,40 (2020), 0,37 (2021) y 0,37 USD (2022).
- **Spread máximo en los 5 minutos del dato:** mediana de 0,27 a 0,53 USD; el peor caso es 1,76 USD (2020).
- **Reloj:** el minuto de mayor rango cae en el minuto exacto del dato en 117 de 159 ventanas, y en +1 a +3 minutos en 26 más. No hay señales de desfase sistemático.

## 4. HistData (control independiente) y calibración contra FundedNext 2024

### 4.1 HistData: control independiente, nunca fusionado

- **Zona horaria:** HistData no está en EST fija, como dice su documentación, sino en hora de Nueva York con horario de verano.
  - En verano coincide con Dukascopy en el 88,9 % de los minutos con esa zona, contra 15,4 % con EST fija.
  - Hay 11 días de evento, todos en las semanas de cambio de hora de marzo y noviembre, con 1 hora de desfase. Esos días son NO APTA.
- **Integridad:**
  - 1.768.891 filas.
  - 240 duplicados y 4 fuera de orden, todos en los cambios de hora de octubre.
  - 0 velas OHLC inconsistentes.
- **Contra Dukascopy, BID con BID en el mismo minuto:**
  - diferencia de cierre mediana 0,000 USD;
  - correlación de las variaciones de 1 minuto: mediana 1,000;
  - el peor p99, de 27 USD, corresponde a los días desfasados.
- **Aptitud:** 145 ventanas APTA y 14 NO APTA. HistData solo tiene BID, sin spread.
- **Qué sirve:** HistData confirma, de forma independiente, los precios y el reloj de Dukascopy en las ventanas de evento. No sirve para el spread ni para la ejecución.

### 4.2 Calibración Dukascopy contra FundedNext 2024 (DEFINITIVA: 44 de 44 días)

Fuentes (scripts registrados, sin cambios): `cobertura_detallada.py` sección 8 y `auditar_m1.py` v2 sección 8 → `auditoria_m1/cobertura_d6_m1/calibracion_44dias/`. Solo se lee 2024; nada de 2025 en adelante. Las secciones 1–7 de la cobertura dieron idénticas a la corrida anterior: la calibración no cambia la aptitud de 2018–22.

| Aspecto | Resultado (44 días: 31 de evento y 13 de control) |
|---|---|
| **Reloj** | El desfase hallado coincide con el supuesto del cargador en **44 de 44** días: NY+6 hasta el 2024-07-05 y **NY+7 desde el 2024-07-09 (ahora verificado)**, incluidos los cambios de hora de marzo y noviembre. |
| **Precio (criterio registrado ±0,15)** | Coincidencia mediana **73,2 %**, peor día 33,1 % (2024-12-11). Ene–jun: 90–99 %. Jul–dic: 33–75 %. Diferencia absoluta mediana 0,110 USD; p99 típico 0,235; peor p99 1,57. |
| **Diagnóstico del deterioro (descriptivo, no registrado)** | Es un **desplazamiento de nivel casi constante**, no un problema de reloj ni de forma: el cierre de FundedNext está entre el BID y el MID de Dukascopy, +0,05 USD sobre el BID en ene–jun y +0,12 a +0,16 en jul–dic. Restando el desplazamiento de cada día, **93–99,8 %** de los minutos coinciden dentro de ±0,15. |
| **Cobertura (07:30–16:00 NY)** | 110 minutos solo en Dukascopy, todos el 2024-07-03 (víspera del 4 de julio: FundedNext cierra antes). 0 minutos solo en FundedNext. |
| **Evento** | CPI/NFP (24 días): minuto de mayor rango igual 24/24; signo del impulso igual 24/24; correlación de 1 min mediana 0,998; rango del minuto del dato FN/Duka 0,93 (0,67–1,04). FOMC (8 días): 8/8, 8/8, 0,997 y 0,98 (0,76–1,03). |
| **Spread** | Mediano: Dukascopy 0,38 USD contra FundedNext 0,15. Máximo en los 5 minutos del dato: 0,53 contra 0,20 (CPI/NFP) y 0,60 contra 0,21 (FOMC). |

**Impacto respecto del preliminar (16 días):**
- El preliminar decía 97,9 % de coincidencia; el definitivo, 73,2 %. La diferencia viene del segundo semestre de 2024, que el preliminar no cubría.
- **No cambia ninguna conclusión de aptitud:** reloj verificado (ahora también NY+7), mismo comportamiento en eventos (minuto, signo, correlación) y spread de Dukascopy mayor (conservador).
- **Limitación nueva:** los **niveles absolutos** de precio no son transferibles entre feeds (desplazamiento de hasta ~0,16 USD). H3 se mide entera dentro de Dukascopy (entrada, stop, objetivo y R en el mismo feed), así que un desplazamiento constante no altera sus R; pero no se puede afirmar que un nivel de Dukascopy sea el nivel exacto que vería FundedNext.
- No se modificó ningún criterio ni protocolo para mejorar la coincidencia (aclaración 3, E). El diagnóstico de desplazamiento es descriptivo y queda aparte.

**Qué conclusiones valen y cuáles no:**
- **Válido:**
  - el reloj de Dukascopy y el comportamiento de precio en eventos (cuándo, hacia dónde y cuánto se mueve) representan bien el feed de FundedNext en 2024;
  - las variaciones minuto a minuto coinciden (correlación ≈ 0,998).
- **Válido con cuidado:**
  - el spread de Dukascopy es mayor que el que informa FundedNext, así que usarlo es **conservador**; la columna de spread de MT5 no se mide igual que ask − bid, así que la comparación no es uno a uno;
  - el nivel absoluto difiere en un desplazamiento casi constante (FundedNext entre BID y MID de Dukascopy).
- **No válido:**
  - **no se puede afirmar que Dukascopy reproduzca la ejecución de FundedNext:** slippage dentro del minuto, rechazos y recotizaciones. Ninguna de las dos fuentes M1 lo mide, y hace falta el historial de órdenes de la cuenta;
  - no se puede extrapolar a 2018–22 que el feed de FundedNext se haya parecido a Dukascopy esos años, porque FundedNext solo tiene datos desde 2024.
- **Limitación del script:** `auditar_m1.py` v2 imprime "NY+-4" en su sección 8. Es un error cosmético de signo en la etiqueta; el desfase UTC que informa es correcto. No se modifica porque el script está registrado. La verificación vale por `cobertura_detallada.py`, que tiene el signo corregido antes de registrarse.

## 5. Matriz de decisión por hipótesis

No se corrió ninguna hipótesis ni se cambió ningún umbral, stop, objetivo o riesgo. **H1–H4 siguen BLOQUEADAS** hasta que JARVIS revise esta matriz.

| | H1 (CPI) | H2 (NFP) | H3 (FOMC) | H4 (compresión previa) |
|---|---|---|---|---|
| **Eventos válidos** | 41 VERIFICADOS completos; **28 con señal** | 29 VERIFICADOS completos; **22 con señal** | **39 de 39** completos (no depende del consenso) | **50 EVALUABLES** (CPI 28, NFP 22) según aclaración 3 · por año 5 / 2 / 8 / 16 / 19 · ver `auditoria_m1/n_efectivo_h4/` |
| **Descartados** | 14 DISCREPANCIA y 35 FALTANTE de FF (compartidos con H2). Ninguno por datos de precio. | NFP 2021-04-02 (hueco en los datos) | ninguno | 69 NO CANDIDATO (consenso no VERIFICADO o sorpresa bajo el umbral) · 1 NO EVALUABLE (NFP 2021-04-02, hueco) · referencia 2016–17: CPI 2017-04-14 inválida (Viernes Santo, 60 min de relleno), se saltea |
| **Cobertura de la ventana crítica** | 100 % de los VERIFICADOS | 29 de 30 | 100 % | 70 de 71 VERIFICADOS |
| **Ticks** | 4 de 60 eventos | 5 de 60 | 0 de 39 | 6 de 120 |
| **Potencia (σ = 1R; α = 0,01)** | MDE 0,60R · 4 % para +0,10R | MDE 0,68R · 3 % para +0,10R | MDE 0,51R · 4 % para +0,10R | Opera solo el grupo con compresión (≈ la mitad de 50, unos 25): MDE ≈ 0,63R; contraste con/sin compresión ≈ 0,90R |
| **Sesgos posibles** | Muestra concentrada en 2021–22 (régimen de inflación alta). Exclusión no aleatoria en el tiempo. | Igual que H1, y además las sorpresas verificadas son algo mayores (p = 0,055). | Ninguno por consenso. 8 reuniones por año. | Igual que H1/H2. La lectura (a) mezcla eventos verificados y no verificados en la referencia. |
| **Limitaciones de ejecución** | Sin ticks: regla del stop primero. Slippage dentro del minuto no medido. Spread de Dukascopy mayor que el de FundedNext. | igual | igual, y además el spread del minuto 14:00 es el más alto | igual |
| **Criterio v1 de subperíodos** | **Imposible:** 5 y 6 operaciones en 2018–19 y 2020, menos de 10, así que cuentan como no positivos | **Imposible:** 2 y 2 | Posible: de 7 a 8 por año | **Imposible:** como mucho 7 y 8 operaciones en 2018–19 y 2020 (menos aún tras el filtro de compresión) |
| **ESTADO** | **ARCHIVADA COMO NO CONFIRMATORIA** (aclaración 3, C) | **ARCHIVADA COMO NO CONFIRMATORIA** (aclaración 3, C) | **TESTEABLE CON LIMITACIONES** | **NO TESTEABLE como prueba de aprobación** (mismo motivo que H1/H2; pendiente de confirmación de JARVIS). Datos aptos. |

**Notas:**
- **N efectivo de H4 (definitivo, `n_efectivo_h4.py` sha256 `4d236c88…`):** 50 EVALUABLES; subperíodos 2018–19 = 7, 2020 = 8, 2021–22 = 35. Cada evaluable tiene 20 referencias válidas listadas con fecha, fuente, archivo, sha256 y calidad (1000 filas, 34 salteadas). No se calculó ningún rango ni compresión.
- **Hallazgo nuevo — H4 tampoco puede aprobar el criterio v1:** con menos de 10 operaciones en 2018–19 y en 2020, por la aclaración 2 ambos cuentan como no positivos, así que no puede ser positiva en 2 de 3 subperíodos, sea cual sea su resultado. Bajar 2016–17 solo agregó referencias; no puede agregar eventos evaluados (aclaración 3, B).
- Los estados NO TESTEABLE de H1 y H2 se deben a la **muestra verificable**, no a los datos de precio: los precios son aptos.
- No se propone cambiar el criterio. Cualquier cambio iría en una versión nueva del preregistro, con su hash y decidida antes de mirar resultados.
- **Decisiones de JARVIS (ronda 5) ya aplicadas** en la aclaración 3 (sha256 `9e2b8b0f…`): referencia de H4 sin exigir consenso; 2016–17 solo como referencia; H1/H2 archivadas como no confirmatorias; H3 hipótesis principal con limitaciones.
- **Pendiente de JARVIS:** confirmar el estado de H4 (NO TESTEABLE como prueba de aprobación por subperíodos) y autorizar por escrito la ejecución de H3 (`CHECKLIST_INTEGRIDAD_H3.md`).
- **Distinción clave:** todo esto es avance de infraestructura y de aptitud de datos. **No es evidencia de ventaja estadística.**

