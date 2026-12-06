# MISSION_002 / C6 — Diseño técnico de la captura de costos de ejecución en FundedNext

Fecha: 2026-12-06. Estado: **DISEÑO Y PREREGISTRO. NO AUTORIZADO PARA CAPTURAR NI PARA OPERAR.**
El preregistro está en `PREREGISTRO_C6.md`. Este documento cubre los entregables 1 a 8 y 10.

## 1. Diseño técnico

**Objetivo.** Medir, en forma prospectiva y descriptiva, cuánto cuesta cotizar en FundedNext (EURUSD, GBPUSD y XAUUSD). Responde "cuánto cuesta participar", no "si una estrategia gana".

**Método.**
- Una vez por día, sobre el terminal MT5 de la PC del usuario, abierto y en solo lectura, se pide el historial de ticks del **día UTC anterior ya terminado**.
- No es un muestreo cada N segundos: se guardan **todos los ticks** que el servidor informa (`copy_ticks_range` con `COPY_TICKS_ALL`). Cada tick trae BID, ASK y la hora en milisegundos.
- Por día y símbolo se guardan dos archivos crudos, sin modificar:
  - los ticks (`*_ticks.csv.gz`);
  - las velas M1 con su columna `spread` (`*_m1.csv.gz`), que sirve de verificación cruzada.
- En cada corrida también se guarda una foto de `symbol_info` (swap, tamaño de contrato, dígitos, punto y modo de cálculo).

**Componentes.**

| Archivo | Qué hace | Toca MT5 |
|---|---|---|
| `factibilidad_mt5.py` | Prueba de factibilidad (entregable 2). Conecta, lista campos y cuenta los ticks de los últimos 10 min. No guarda precios ni datos personales. | sí, solo lectura |
| `captura_c6.py` | Captura diaria (entregable 7). Escribe los archivos crudos, el sha256 y el manifiesto. | sí, solo lectura |
| `verificar_c6.py` | Auditoría (entregable 8). Recalcula hashes y busca huecos en el manifiesto. | no |
| `test_c6.py` | 30 pruebas **sintéticas** con un módulo `MetaTrader5` falso. Salida en `salida_test_c6.txt`. | no (simulado) |

**Decisiones clave.**

1. **Hora del servidor.** Se asume NY + 7 h (UTC+2 en el invierno de EE. UU. y UTC+3 en el verano), como se verificó en D6 (44/44 días).
   - Cada corrida lo **vuelve a comprobar en vivo**: compara la hora del último tick con el reloj UTC de la PC, con una tolerancia de 300 s.
   - Si no coincide, la corrida **se detiene sin escribir nada**.
   - Con el mercado cerrado (tick viejo), el resultado queda registrado como "no concluye".
2. **Conversión a UTC.** Se convierten las horas del servidor con la zona `America/New_York` fecha por fecha (zoneinfo), de modo que los cambios de horario quedan cubiertos.
   - En el crudo se guarda la hora del servidor tal cual. La conversión es parte del análisis y está probada en las pruebas sintéticas.
3. **Ventana de pedido.** Se pide [D − 4 h, D + 1 día + 4 h] en UTC.
   - El paquete de Python no deja del todo claro si interpreta la hora pedida como UTC o como hora del servidor. Con 4 h de margen, el día UTC completo queda cubierto en los dos casos, porque el desfase es de 2 a 3 h.
   - Las horas solapadas entre días vecinos se guardan dos veces. El análisis usa cada tick una sola vez, del archivo de su propio día UTC.
4. **Guarda prospectiva.**
   - Nunca se captura antes de T0, ni el día en curso, ni después de T_FIN = T0 + 91 días.
   - Si T0 todavía no llegó, la corrida se detiene antes de conectar.
5. **Append-only.**
   - Ningún archivo se sobrescribe: se abre en modo `xb`, y si ya existe, se detiene.
   - El manifiesto `MANIFIESTO_C6.jsonl` solo agrega líneas.
   - El gzip es determinista (mtime = 0), así que el sha256 depende solo del contenido.
6. **Durante la captura no se calcula ninguna estadística de spread.** Solo se registran controles de calidad (conteos), para no "mirar" antes de terminar.

## 2. Prueba de factibilidad de captura

`factibilidad_mt5.py` debe correrse **en la PC Windows del usuario**, con el terminal FundedNext abierto, y **solo después del OK de JARVIS**:

```
python -I factibilidad_mt5.py C:\ruta\c6_factibilidad
```

Comprueba:
1. la conexión sin credenciales;
2. que existen los 3 símbolos y sus campos de costo;
3. que hay ticks con BID y ASK separados (solo cuenta cuántos hay en los últimos 10 min);
4. el reloj del servidor (NY + 7);
5. el tipo de cuenta (demo, real o concurso), el servidor y la moneda.

**No lee el usuario, el nombre ni el saldo, y no guarda precios.** Las pruebas sintéticas verifican las tres cosas.

Además, sirve para estimar el volumen (ticks cada 10 min, multiplicado por 144) y el espacio en disco.

**Pendiente de la PC del usuario.** En la nube no hay MT5: el paquete `MetaTrader5` existe solo para Windows. Por eso la factibilidad **real** sigue sin verificar. Lo que está verificado es la lógica, con datos simulados.

## 3. Inventario de fuentes

| Costo | Fuente | Estado | Cómo se registra |
|---|---|---|---|
| Spread BID/ASK | Ticks MT5 FundedNext (`copy_ticks_range`) | medible (cotizado, no ejecutado) | crudo + sha256 |
| Spread de cierre de vela M1 | `copy_rates_range` (columna `spread`, en puntos) | medible, solo como verificación cruzada | crudo + sha256 |
| Swap | `symbol_info` (`swap_long`, `swap_short`, `swap_mode`, `swap_rollover3days`) | **documentado por el terminal**, no cobrado | foto diaria + sha256 |
| Comisión metales | Ayuda oficial de FundedNext, artículo 10701368 ("effective from 12/01/2026"): lotes × tamaño de contrato × precio de apertura × 0,0016 %. Ejemplo oficial: 1 lote XAUUSD a 4466,22 = USD 7,14 | **documentada pero ambigua**: no aclara si es por lado o ida y vuelta, ni el formato de la fecha (¿1 de diciembre o 12 de enero?) | se cita, no se mide |
| Comisión FX | Mismo artículo: la tabla está **en una imagen** que no se pudo leer como texto. Fuentes de terceros dicen USD 5 por lote ida y vuelta | **DESCONOCIDA** hasta verificar la imagen oficial; los terceros no cuentan | "desconocida" |
| Deslizamiento (slippage) | — | **NO MEDIBLE** en solo lectura | "no medido" |
| Recotizaciones / rechazos | — | **NO MEDIBLE** en solo lectura | "no medido" |
| Latencia | — | **NO MEDIBLE**: el historial de ticks no trae la hora de llegada local | "no medido" |

**Nota sobre H3.** La fórmula oficial de metales, de alrededor de USD 0,071 por onza a 4466, **no coincide** con el supuesto de 0,06 por onza que usó H3. H3 queda **cerrada e intacta** y esta diferencia no se usa para reinterpretarla. Se informa solamente para el inventario.

## 4. Limitaciones de MT5 en modo lectura

1. **Las cotizaciones observadas no son precios de ejecución.** El spread es el costo cotizado. El costo real de una orden puede ser mayor por deslizamiento, recotización, rechazo o latencia, y nada de eso se observa sin operar.
2. **El spread no reemplaza al costo total**, y menos aún a la rentabilidad.
3. **El feed depende de la cuenta.** Lo que se mide vale para esa cuenta y ese servidor. Una cuenta demo o de evaluación puede tener un feed distinto del de una cuenta fondeada; se registra `trade_mode`.
4. **El historial de ticks depende de lo que guarde el broker.** Si la PC estuvo apagada, la corrida siguiente recupera los días pendientes siempre que el servidor todavía los tenga. Si no los tiene, el día queda FALTANTE y no se rellena.
5. **Los ticks pueden estar agregados por el servidor.** No es un libro de órdenes. No hay profundidad ni volumen real en FX.
6. **La hora es la del servidor.** No hay sello de recepción local.
7. **El swap y la comisión documentados no son cargos observados.** Para observarlos haría falta operar, y eso está prohibido.

## 5. Frecuencia y duración

- **Frecuencia de registro: todos los ticks.** Un muestreo cada N segundos perdería ensanchamientos de menos de N segundos, que son justamente los que más cuestan en eventos y en el rollover. Guardar todo cuesta poco espacio y evita elegir N.
- **Frecuencia de corrida: una vez por día** (por ejemplo, a las 01:00 UTC), con el día anterior completo.
  - Si se saltea un día, la corrida siguiente lo recupera; el manifiesto guarda el día pedido y el momento de la captura.
  - Se puede programar con el Programador de tareas de Windows, pero eso **requiere la autorización de captura**.
- **Duración: 13 semanas** (T0 + 91 días). Son unos 65 días hábiles por símbolo, y en ese período caen unas 3 publicaciones de CPI y 3 de NFP, entre 1 y 2 reuniones FOMC y unos 13 rollovers de fin de semana. La justificación está en el preregistro, punto 12.

## 6. Estructura de almacenamiento

```
CARPETA_CAPTURA/                      (fuera del repo; en la PC del usuario)
  MANIFIESTO_C6.jsonl                 append-only: una línea por corrida, por foto de symbol_info y por día-símbolo
  crudo/EURUSD/EURUSD_YYYYMMDD_ticks.csv.gz   time,bid,ask,last,volume,time_msc,flags,volume_real (sin pérdida)
  crudo/EURUSD/EURUSD_YYYYMMDD_m1.csv.gz      time,open,high,low,close,tick_volume,spread,real_volume
  crudo/GBPUSD/…  crudo/XAUUSD/…
  symbol_info/symbol_info_YYYYMMDDTHHMMSSZ.json
```

**Qué registra el manifiesto.**
- **Por cada día-símbolo:**
  - los sha256 de los archivos de ticks y de velas M1;
  - la ventana pedida y el momento de la captura;
  - los controles de calidad (ticks en la ventana y en el día UTC, minutos con tick, hueco máximo, cotizaciones cruzadas o bloqueadas, BID o ASK faltantes, horas no monótonas y duplicados).
- **Por cada corrida:** el resultado del chequeo de reloj.

**Volumen y destino.**
- Volumen estimado: lo confirma la factibilidad. A modo de referencia, unos 100–300 mil ticks por día en el oro equivalen a unos 2–8 MB comprimidos.
- Los crudos **no se suben al repo**, que solo guarda los scripts y el diseño. Al cerrar el estudio se sube el manifiesto con sus hashes y se respalda el crudo fuera del repo. Cómo respaldarlo lo decide la autorización.

## 7. Script de captura y pruebas sintéticas

`captura_c6.py`:

```
python -I captura_c6.py CARPETA_CAPTURA T0 [--hasta AAAA-MM-DD]
```

Ninguna prueba se conectó a MT5. El terminal es un módulo falso.

`test_c6.py` corre 30 pruebas, todas en OK (`salida_test_c6.txt`). Cubren:
- **Reloj y zona horaria:**
  - desfase invierno/verano;
  - conversión del servidor a UTC en 1371 instantes de 2027 a través de los dos cambios de hora;
  - corte si el reloj difiere en 1 h;
  - "no concluye" con el mercado cerrado.
- **Solo lectura:** el código no contiene `order_send`, `order_check`, `order_calc`, `positions_get`, `orders_get` ni `history_*`, ni hace login ni usa contraseñas. Los símbolos están fijos en 3.
- **Guardas:**
  - nada antes de T0;
  - nunca el día en curso;
  - tope en T0 + 91;
  - `--hasta` respetado;
  - T0 en el futuro detiene la corrida sin conectar.
- **Crudo sin pérdida:**
  - mismas filas y mismos valores que devolvió el terminal;
  - la ventana pedida es exacta;
  - el sha256 coincide con el manifiesto.
- **Append-only:**
  - una segunda corrida no crea ni cambia nada;
  - escribir sobre un archivo existente detiene la corrida;
  - el gzip es determinista.
- **Anomalías:** la cotización cruzada se cuenta y se conserva, y un hueco de 30 min se detecta y **no se interpola** (1410 minutos con tick de 1440).
- **Factibilidad:** no guarda login, nombre, saldo ni precios.
- **Verificador:** detecta un archivo alterado y un archivo fuera del manifiesto.

## 8. Controles de integridad

1. **Antes de cada corrida**, el sha256 de `captura_c6.py` tiene que coincidir con el registrado (`REGISTRO_PREREGISTROS.txt`). Si no coincide, no se corre.
2. **Reloj en vivo** en cada corrida. Si difiere, se detiene sin escribir.
3. **Escritura exclusiva y manifiesto append-only**, con el sha256 por archivo en el momento de la captura.
4. **No se interpola, no se rellena y no se borra.** Los ticks anómalos (cruzados, duplicados o fuera de orden) se cuentan y se conservan en el crudo.
5. `verificar_c6.py`, al menos una vez por semana y al cierre:
   - recalcula todos los sha256;
   - busca archivos fuera del manifiesto, días-símbolo duplicados y fallas de reloj;
   - sale con código 1 ante cualquier problema.
6. **Ante cualquier falla de integridad:**
   - se detiene la captura;
   - se informa a JARVIS;
   - no se corrige en silencio. Cualquier cambio se hace con una aclaración nueva con hash.
7. **Privacidad:** no se lee ni se guarda el usuario, el nombre ni el saldo de la cuenta.

## 10. Plan de auditoría

| Momento | Control | Quién | Resultado esperado |
|---|---|---|---|
| Antes de T0 | Commit del preregistro con hash; el anexo de eventos (calendarios oficiales BLS y Fed de la ventana) se registra con su hash en `REGISTRO_PREREGISTROS.txt` | Claude → JARVIS | hash publicado antes del primer dato |
| Antes de T0 | Factibilidad real en la PC (`factibilidad_mt5.py`) y revisión del JSON | usuario → JARVIS | 3 símbolos con BID/ASK, reloj OK, sin datos personales |
| Cada corrida | sha256 del script = registrado; reloj OK; manifiesto con una línea por día-símbolo | script | corte automático si algo falla |
| Semanal | `verificar_c6.py` (código 0) y conteo de días FALTANTE o INSUFICIENTE (solo calidad, sin spreads) | usuario/Claude | informe de cobertura a JARVIS |
| Antes de T_FIN | Script de análisis escrito, probado con datos sintéticos y registrado con hash **antes** de ver estadísticas de spread | Claude → JARVIS | hash del análisis antes del cierre |
| Cierre | `verificar_c6.py` final; manifiesto y hashes al repo; análisis ejecutado **una sola vez**; informe descriptivo con las limitaciones del punto 4 | Claude → JARVIS | informe C6 |

**No se agregan instrumentos, ni se cambian la frecuencia, la duración o las definiciones, una vez empezada la recolección.**
