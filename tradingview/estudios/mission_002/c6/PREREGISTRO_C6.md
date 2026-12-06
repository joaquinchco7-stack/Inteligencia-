# PREREGISTRO MISSION_002 / C6 — Caracterización prospectiva de costos de ejecución en FundedNext

Versión 1. Fecha de registro: 2026-12-06. Se registra **antes de que exista cualquier dato de la captura**.
Estado: **NO AUTORIZADO PARA CAPTURAR NI PARA OPERAR.** La captura empieza solo con una autorización escrita posterior de JARVIS.

**Regla de cambios.** Este protocolo no se modifica después de la primera corrida de captura. Cualquier cambio necesario se hace en una aclaración nueva con hash, registrada en `REGISTRO_PREREGISTROS.txt`, donde se indica qué datos ya existían al hacerla.

**Scripts congelados (sha256).**

| Script | sha256 |
|---|---|
| `captura_c6.py` | 293feb06a2a3cdc63e4d3eda8f0c76891062209c8d940ff6fe44d40be27ac45c |
| `factibilidad_mt5.py` | 8d0dbaea75f1fca4cdd785bc05d366640f594dde77ec6c4b60bce5640a37ba40 |
| `verificar_c6.py` | 26eb557463651ca251a8160325f712326af4366b7bd332e883642604d0a42098 |
| `test_c6.py` (30 pruebas sintéticas, todas OK) | 7ead4bc051f39d24b8d27b96c4c2ae9a422e443585fa92e0d58427e92fc8dde2 |

---

## 1. Hipótesis descriptiva

Este estudio es **descriptivo**. No contrasta ninguna regla de trading, no busca un edge y su resultado no autoriza a operar.

**H-C6.** En FundedNext, el spread BID/ASK cotizado de EURUSD, GBPUSD y XAUUSD:
- (a) varía de forma sistemática según la hora de NY y la sesión;
- (b) se ensancha en tres momentos concentrados: el rollover diario (16:55–17:15 NY), la primera hora después de la apertura semanal y las ventanas de eventos programados (CPI, empleo y FOMC);
- (c) es mínimo en el solapamiento Londres–NY.

**Comparación preespecificada.** Para cada símbolo se calcula la razón entre la mediana del spread ponderada por tiempo en el **rollover** y la del **solapamiento (08:00–12:00 NY)**, con un IC 95 % por bootstrap de días.

La parte (b) se considera "observada" si el límite inferior del IC es mayor que 1. Esta es una descripción con incertidumbre, **no una prueba de rentabilidad**.

## 2. Instrumentos

EURUSD, GBPUSD y XAUUSD, con los nombres de símbolo de FundedNext. Están fijos en el código y **no se agregan instrumentos**.

## 3. Período de captura

- **T0** es el primer lunes UTC posterior a la autorización escrita de captura.
- Antes de la primera corrida, T0 se registra en `REGISTRO_PREREGISTROS.txt` con una línea append-only, junto con el anexo de eventos (punto 10).
- **T_FIN = T0 + 91 días**, que son 13 semanas. El período cubre los días UTC desde T0 hasta T_FIN − 1, ambos incluidos.
- Todos los datos son **prospectivos**: no existen en la fecha de este registro.

**Aclaración.** Las fechas caen en 2027, que en el calendario es "2025+". Esto **no** abre el holdout histórico cerrado de Mission 001: son datos que todavía no existen. Mientras dure la captura no se abre ni se analiza ningún dato histórico de 2025 en adelante.

## 4. Frecuencia de muestreo

**Se guardan todos los ticks** que informa el servidor (`COPY_TICKS_ALL`), sin muestreo periódico.

Muestrear cada N segundos pierde los ensanchamientos que duran menos de N, que son los más costosos (eventos y rollover). Además, obligaría a elegir N, un grado de libertad que no hace falta. El costo de almacenamiento es bajo.

La captura corre una vez por día, sobre el día UTC anterior ya completo. Las velas M1 (columna `spread`) se guardan solo como verificación cruzada.

## 5. Criterios de calidad

Cada día-símbolo con mercado abierto queda clasificado en una de tres categorías:

- **VÁLIDO.** Cumple las cuatro condiciones:
  - el archivo está capturado y su sha256 coincide con el del manifiesto;
  - el reloj de la corrida dio "OK", o "no concluye" con mercado cerrado;
  - al menos el 95 % de los minutos de mercado abierto tiene un tick o más;
  - no hay horas no monótonas.
- **INSUFICIENTE.** Fue capturado pero no cumple alguna de esas condiciones. Se conserva, se marca y se informa por separado.
- **FALTANTE.** El servidor no lo devolvió o no se pudo capturar.

**Mercado abierto** = desde la apertura del domingo hasta el cierre del viernes, según el horario de sesión del símbolo, menos los feriados en los que el terminal no muestre cotización. En cada día se informan los minutos esperados y los observados.

## 6. Manejo de datos faltantes

**No se interpola, no se rellena y no se sustituye** con otra fuente (ni Dukascopy, ni HistData).

- **Días.** Un día FALTANTE queda faltante. Si la PC estuvo apagada, la corrida siguiente lo pide de nuevo, y queda registrado con qué retraso se capturó.
- **Huecos dentro del día.** En el cálculo ponderado por tiempo, un tick vale hasta el siguiente, con un **tope de G = 60 s**. Más allá de 60 s sin ticks, ese tiempo se registra como "sin cotización" y no se atribuye ningún spread. Lo que se informa es el porcentaje de tiempo sin cotización.

## 7. Definición exacta del spread

Por tick *i*, con BID > 0 y ASK > 0:

- `spread_precio_i = ask_i − bid_i`, en unidades de precio (USD por onza en XAUUSD).
- `spread_puntos_i = spread_precio_i / point`, donde `point` sale de `symbol_info`.
- `spread_bps_i = 10 000 × (ask_i − bid_i) / ((ask_i + bid_i) / 2)`.
- Ticks con `ask < bid` (**cruzados**): se excluyen de las estadísticas de spread y se informan como conteo.
- Ticks con `ask = bid` (**bloqueados**): se incluyen con spread 0 y también se cuentan.
- Ticks con BID o ASK igual a 0: se excluyen y se cuentan.

Se usan dos ponderaciones:

- **Ponderación por tiempo** (principal). Cada tick pesa el tiempo que transcurre hasta el siguiente, con el tope de G = 60 s, en milisegundos (`time_msc`). Representa el spread que enfrenta una orden enviada en un instante al azar.
- **Ponderación por tick** (secundaria). Todos los ticks pesan igual.

Cada tick se asigna a su día UTC por su hora convertida desde el servidor (NY + 7, por fecha). Cuando las ventanas de dos días se solapan, se usa solo el archivo del día al que pertenece el tick.

**El spread no es el costo total.** La comisión y el swap se informan aparte, como valores documentados, y el deslizamiento, las recotizaciones, los rechazos y la latencia se informan como **no medidos**.

## 8. Estadísticas descriptivas

Para cada símbolo y cada estrato, en precio, puntos y bps, y en las dos ponderaciones, se calculan:

- la mediana, la media, los percentiles 10, 25, 75, 90, 95 y 99, y el máximo;
- el porcentaje de tiempo con spread igual o mayor al doble de la mediana del estrato;
- el porcentaje de tiempo sin cotización.

**La unidad de variabilidad es el día**, porque los ticks dentro de un mismo día no son independientes.

- Para cada estrato y cada día se calcula la mediana diaria. Luego se informa la distribución de esas medianas entre días (mediana y rango intercuartil).
- Los IC 95 % se obtienen por **bootstrap de días**, con 10 000 réplicas y semilla 20270104.
- La razón del punto 1 usa el mismo bootstrap: se remuestrean días, no ticks.

También se informan los valores documentados de `symbol_info` (swap largo y corto, día de swap triple, tamaño de contrato) y su variación a lo largo del período.

## 9. Estratificación por sesión y hora

- **Hora:** hora de NY (0–23), con la zona `America/New_York` aplicada fecha por fecha.
- **Sesiones** (hora de NY):

  | Sesión | Horario NY |
  |---|---|
  | Asia | 19:00–03:00 |
  | Londres | 03:00–08:00 |
  | Solapamiento Londres–NY | 08:00–12:00 |
  | Tarde de NY | 12:00–16:55 |
  | **Rollover** | 16:55–17:15 (el cierre del día de servidor es a las 17:00 NY) |
  | Posrollover | 17:15–19:00 |
- **Estados especiales:**
  - **apertura semanal:** los primeros 60 min después de la apertura del domingo;
  - **cierre semanal:** los últimos 60 min antes del cierre del viernes;
  - **feriado:** días feriados de EE. UU. o del Reino Unido con mercado abierto, según una lista fija que se registra en el anexo antes de T0.
- **Día de la semana.**
- **Volatilidad:** terciles del rango diario BID (máximo − mínimo del día UTC), calculados **dentro de la muestra C6** por símbolo. Es un estrato descriptivo, no una señal.

## 10. Manejo de eventos

**Eventos preregistrados.** Antes de T0 se arma un anexo, `ANEXO_EVENTOS_C6.csv`, con todos los eventos de la ventana [T0, T_FIN) tomados de los calendarios oficiales:
- BLS (CPI y Employment Situation, a las 08:30 NY);
- Reserva Federal (comunicado FOMC, a las 14:00 NY).

El anexo se registra con su sha256 en la misma línea append-only que T0. Después de T0 no se agregan ni se quitan eventos. Si un evento cambia de fecha oficialmente, se registra una aclaración y se usan las dos fechas, marcadas.

**Ventana de evento:** desde 15 minutos antes hasta 30 minutos después de la hora oficial.

**Control:** la misma franja horaria de NY en todos los días hábiles **sin** evento del mismo día de la semana dentro de la captura.

Hay unos 3 CPI, unos 3 NFP y 1 o 2 FOMC, así que el N es chico. **Los resultados de eventos son solo descriptivos** (evento contra control, por evento y en conjunto), sin pruebas de hipótesis. Cada minuto de cada ventana de evento lleva una marca de "evento preregistrado".

## 11. Reglas de anomalías

Ninguna anomalía se borra ni se corrige.

- **Anomalías de datos.** Se cuentan y se informan por día-símbolo:
  - ticks cruzados, bloqueados o con BID/ASK en 0;
  - horas no monótonas;
  - duplicados exactos;
  - huecos de más de 60 s con mercado abierto.
- **Episodio de ensanchamiento:** un tramo continuo con spread igual o mayor al doble de la mediana del estrato (símbolo × hora NY, mediana de toda la captura). Se informan la cantidad de episodios, su duración, el pico y en qué estrato o evento ocurren.
- **Spread extremo:** spread mayor a 10 veces la mediana del estrato. Se informa uno por uno, con la hora y el contexto, y no se excluye.
- **Discrepancia con M1:** si la mediana diaria del spread de cierre de las velas M1 difiere más de un 50 % de la mediana diaria por tick, se marca el día y se informa. No se excluye.

## 12. Tamaño muestral y justificación

- **13 semanas** dan unos 65 días hábiles por símbolo y unos 195 días-símbolo en total.
- Con el día como unidad, cada celda **símbolo × hora NY** tiene unas 65 observaciones diarias. Eso basta para estimar la mediana diaria con un IC por bootstrap razonablemente estrecho: el error estándar de una media diaria cae como 1/√65 ≈ 0,12 desvíos entre días.
- El período cubre unos 13 rollovers de fin de semana, unos 3 CPI, unos 3 NFP, 1 o 2 FOMC, al menos un fin de mes y un fin de trimestre. Si T0 cae entre marzo y abril o entre octubre y noviembre, cubre también un cambio de horario.
- Más tiempo aportaría poco a la descripción por hora y retrasaría el siguiente paso. Menos tiempo dejaría menos de 2 eventos de cada tipo.
- **No se busca potencia para eventos.** Por eso los eventos son descriptivos.

## 13. Límites de representatividad

1. **Una cuenta, un servidor y un feed.** No se generaliza a otras cuentas, a cuentas fondeadas ni a otros brokers. Se registra `trade_mode` (demo, real o concurso).
2. **Cotizado no es lo mismo que ejecutado.** No se miden el deslizamiento, las recotizaciones, los rechazos ni la latencia, y el costo real puede ser mayor.
3. **13 semanas de una época concreta.** Los regímenes de volatilidad, las crisis y los cambios de proveedor de liquidez pueden cambiar los spreads.
4. **La comisión de metales está documentada pero es ambigua** (por lado o ida y vuelta; formato de la fecha de vigencia). **La comisión de FX es DESCONOCIDA**, porque la tabla oficial está en una imagen sin verificar.
5. **El swap es el que informa el terminal**, no el que se cobra.
6. **Ningún resultado de C6 es evidencia de rentabilidad** ni sirve para elegir parámetros de una estrategia en datos contaminados (`REGISTRO_CONTAMINACION_DATOS.md`).

## 14. Criterios de cierre

- **Cierre normal en T_FIN.** Hacen falta cuatro pasos:
  1. que `verificar_c6.py` termine con código 0;
  2. un conteo final de los días VÁLIDOS, INSUFICIENTES y FALTANTES;
  3. que el script de análisis haya quedado **registrado con hash antes de T_FIN**, probado solo con datos sintéticos y sin mirar estadísticas de spread de la captura;
  4. que el análisis se ejecute **una sola vez**.
- **Estudio INCOMPLETO.** Si más del 20 % de los días-símbolo con mercado abierto son INSUFICIENTES o FALTANTES, el estudio se informa como INCOMPLETO. Se informa igual, pero no sirve como referencia de costos sin una aclaración.
- **Estadística principal:** sobre los días VÁLIDOS. **Sensibilidad:** sobre todos los días capturados. Se informan las dos.
- **Corte anticipado** ante una falla de integridad: reloj distinto, intento de sobrescritura, sha256 que no coincide o script con un hash distinto del registrado. Se detiene la captura y se informa a JARVIS. Solo se retoma con una aclaración nueva con hash.
- **No hay extensión ni acortamiento** del período según lo que se vea.

## 15. SHA-256

El sha256 de este archivo se calcula después de escribirlo y se registra en `REGISTRO_PREREGISTROS.txt` (append-only), junto con los de `DISENO_C6.md` y los scripts de la tabla inicial. El commit de registro es anterior a cualquier dato de la captura.
