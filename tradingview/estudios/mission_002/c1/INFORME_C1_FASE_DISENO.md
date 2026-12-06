# MISSION_002 / C1 — Fase de diseño: reconstrucción, factibilidad teórica y potencia

Fecha: 2026-12-06.
Estado: **DISEÑO DOCUMENTAL. No se descargaron, abrieron ni analizaron precios.** Tampoco se conectó MT5, se tocó C6 ni se compró nada.

Autorización: "MISSION_002 / C1: AUTORIZACIÓN DE DISEÑO Y PREREGISTRO (SIN EJECUCIÓN)". Instrumentos: EURUSD y GBPUSD.

**Resultado:** **RECOMENDACIÓN: ARCHIVAR C1 COMO NO TESTEABLE** con los datos que hoy están permitidos (punto 6). Por eso, y porque la correspondencia con la versión publicada **no es inequívoca** (punto 1.3), **no redacté el preregistro final ni el script de investigación**: la autorización pedía no avanzar en ese caso. El detalle está en el punto 8.

---

## 1. Hipótesis reconstruida (Melvin y Prins)

### 1.1 Fuentes leídas

- **Versión publicada:** Melvin, M. y Prins, J. (2015), *Journal of Financial Markets* 22, 50–72, DOI 10.1016/j.finmar.2014.11.001.
  - Leí solo el resumen, los highlights, la introducción y fragmentos de cada sección, en la página de ScienceDirect.
  - **El texto completo es de pago. No lo compré, porque las compras están prohibidas.**
- **Versión de trabajo completa:** Melvin y Prins (nov. 2013), "Equity hedging and exchange rates at the London 4pm Fix", presentada en el Third FX Workshop del ECB (PDF público en ecb.europa.eu). La llamo "WP" en adelante.

### 1.2 Lo que dice cada versión

| Elemento | WP 2013 (texto completo) | Publicada 2015 (solo fragmentos) |
|---|---|---|
| Muestra FX | 2004-04-28 a 2012-12-31; TWAP de 5 min de brokers electrónicos | "2004–2013" |
| Monedas | 10: USD, EUR, JPY, GBP, CAD, AUD, SEK, NOK, CHF, NZD | 8: USD, EUR, JPY, GBP, CAD, AUD, SEK, CHF |
| Índices accionarios | Datastream Total Market (TOTMKUS, TOTMKEM, TOTMKUK, …), log-diferencias diarias | "el índice del país como proxy de las tenencias agregadas" |
| Predictor | Rendimiento accionario del país "desde el primer hasta el anteúltimo día del mes (cierre a cierre)" | Rendimiento accionario "hasta el anteúltimo día del mes", ponderado por **α_i de la ec. (12)**: participación en la capitalización mundial, tenencias externas H_i (IMF CPIS) y liquidez de la moneda |
| Variable dependiente | Rendimiento de la moneda de 15:00 a 16:00 de Londres el último día del mes (positivo = la moneda se fortalece) | Rendimientos de **cada hora** de 08:00 a 19:00 de Londres del último día; resultado principal en la hora previa al fix |
| Estimación | Panel con rendimientos **demeaned** en el corte transversal (FX y acciones), con el USD tratado como una moneda más | Panel (fragmentos); detalle de la ec. (12) no disponible |
| Efecto | β = −0,0142 (R² = 0,03; F = 25,5, p = 0,00): una suba accionaria de 10 % implica 14 pb de depreciación de la moneda en la hora previa al fix | "equity market appreciation over the month predicts currency depreciation before the end-of-month fix" |
| Reversión | El 72 % del movimiento de 15:00 a 16:00 se revierte antes del mediodía siguiente en fin de mes (ec. 5) | — |

### 1.3 Correspondencia para EURUSD y GBPUSD

1. **Índices.** Para la Eurozona, el índice total del mercado (Datastream TOTMKEM); para el Reino Unido, TOTMKUK; para EE. UU., TOTMKUS. Son de pago y no hay acceso, así que haría falta un proxy gratuito. Ver punto 2.2: el proxy es una fuente de discrepancia.
2. **Rendimiento mensual.**
   - Log-rendimiento de precio cierre a cierre, en moneda local, hasta el cierre de T−1 (el día hábil anterior al último del mes).
   - **Ambigüedad 1:** el WP dice "desde el primer día" del mes. La lógica de cobertura (el gestor ajusta según el cambio de valor desde el ajuste anterior) apunta a "desde el cierre de T−1 del mes anterior". Las dos definiciones difieren en uno o dos días de rendimiento. No elijo entre ellas porque sería reinterpretar.
   - **Ambigüedad 2:** índice de precio o de retorno total. Los TOTMK de Datastream suelen ser de precio, pero no está confirmado en el texto.
3. **Período sin look-ahead.**
   - El cierre de T−1 de cada índice (EE. UU. a las 21:00 de Londres, Europa y Reino Unido antes) es anterior a la entrada, a las 15:00 de Londres del día T.
   - Si el índice no cotizó en T−1, se usa el último cierre disponible a esa fecha. Está documentado y probado en el calendario.
4. **Traducción a una señal de par.**
   - En el panel del WP, el rendimiento de la moneda frente al USD y el accionario se demeanean en el corte transversal. Si β es común, la diferencia entre dos países no depende de la media. Por eso, para un par XXXUSD:

     E[r_XXXUSD(15→16, T)] = β · (r_EQ,XXX − r_EQ,US),  con β < 0.
   - **EURUSD:** si la Eurozona superó a EE. UU. en el mes (r_EQ,EZ − r_EQ,US > 0), se espera que el EUR se deprecie frente al USD, o sea **vender EURUSD** de 15:00 a 16:00 de Londres. En el caso inverso, comprar.
   - **GBPUSD:** igual, con el Reino Unido contra EE. UU.
5. **Signo y mecanismo.**
   - Si sube el mercado del país X, los inversores extranjeros con acciones de X cubiertas tienen más exposición en la moneda de X y deben **vender** esa moneda a término para seguir cubiertos.
   - Los inversores de X con acciones de EE. UU. hacen lo contrario con el USD.
   - El flujo neto depende del rendimiento **relativo**. Por eso el signo es negativo.
6. **Lo que NO es inequívoco.** La versión publicada pondera cada país por **α_i** (ec. 12), con capitalización, tenencias externas y liquidez. Sin el texto completo no puedo reconstruir α_i. La equivalencia de arriba vale para la especificación del WP con β común. **Si la publicada usa α_EZ ≠ α_US, la señal de un par no es la simple diferencia de rendimientos.** Pueden cambiar la magnitud y hasta el signo cuando los rendimientos son de signos distintos.

**Conclusión del punto 1.** La especificación del WP es reconstruible y la señal es inequívoca **para el WP**. La correspondencia con la versión **publicada** no es inequívoca: falta la ec. (12). Para resolverlo hay dos caminos:
- (a) que el usuario consiga el texto publicado por una vía legítima y gratuita, como una biblioteca o pedírselo al autor;
- (b) que JARVIS acepte el WP como especificación de referencia, declarándolo.

## 2. Inventario de fuentes (documental, sin descargar precios)

### 2.1 FX intradía

| Fuente | Cobertura declarada | Zona horaria | Granularidad | Licencia y costo | Limitaciones |
|---|---|---|---|---|---|
| **Dukascopy** (exportador web; `.bi5` horarios; dukascopy-node, Tickstory) | EURUSD desde 2003-05-04 21:00; GBPUSD desde 2003-05-05 (dukascopy-node.app y tickstory.com) | UTC/GMT, ms | tick, BID y ASK | gratis; términos de uso de Dukascopy (uso propio, sin redistribución) | feed de un solo banco (ECN suizo); spreads de 2003–2015 distintos de los actuales y de FundedNext; huecos de descarga posibles; **no es el precio del fix WM/R** |
| HistData.com | M1 desde ~2000 (según el sitio) | EST sin DST | M1, solo BID | gratis, uso personal | sin ASK → no sirve para costos; **no se mezcla con Dukascopy** (regla del proyecto) |
| WM/Reuters fixes históricos | — | — | — | **de pago** (LSEG/Refinitiv) | **excluido** |

### 2.2 Índices accionarios diarios

| Necesidad | Usado por Melvin y Prins | Proxies gratuitos | Limitaciones |
|---|---|---|---|
| EE. UU. | Datastream TOTMKUS (de pago) | S&P 500 (Yahoo `^GSPC`, Stooq `^SPX`); MSCI USA (descarga de fin de día en msci.com) | S&P 500 ≠ mercado total; cobertura y política de ajustes de Yahoo y Stooq **sin verificar** (verificarla requiere bajar datos, lo que no está autorizado) |
| Eurozona | Datastream TOTMKEM (de pago) | EURO STOXX 50 (Yahoo `^STOXX50E`); MSCI EMU (msci.com) | EURO STOXX 50 tiene 50 acciones y no es el mercado total; la fecha de inicio en Yahoo no está verificada; **un proxy distinto puede cambiar la señal en meses con rendimientos relativos chicos** |
| Reino Unido | Datastream TOTMKUK (de pago) | FTSE 100 (Yahoo `^FTSE`, Stooq `^UKX`); FTSE All-Share; MSCI UK | igual que arriba |

La cobertura de los índices es **declarada, no verificada**. Verificarla empíricamente requiere una autorización posterior.

### 2.3 Fix y metodología

- **Hasta el 2015-02-13:** ventana de **1 minuto** (15:59:30–16:00:30, hora de Londres). Mediana de cotizaciones muestreadas cada segundo (EBS para EUR, JPY y CHF; Reuters para el resto, entre ellos GBP).
- **Desde el 2015-02-15:** ventana de **5 minutos** (15:57:30–16:02:30), con más fuentes de precio. Recomendación del FSB, anunciada por WM. Fuentes: BIS, discurso del 13-02-2015; presentación de WM en el ECB, 2015-11-12; FCA Occasional Paper 46.
- El primer fin de mes con la ventana nueva es el **2015-02-27**.
- **2013-06-12:** Bloomberg publica las denuncias de manipulación del fix. A partir de ahí cambian las prácticas de los bancos (cobro por las órdenes al fix, más negociación antes de la ventana; Ito y Yamada, NBER WP 23327). Es una ruptura institucional **dentro** de la muestra de Melvin y Prins.
- "16:00 de Londres" es hora local (GMT en invierno, BST en verano). El WP escribe "GMT", pero el fix es a las 16:00 hora de Londres.

## 3. Calendario reproducible y N esperado

`calendario_mde_c1.py` genera `calendario_c1.csv` a partir de reglas, sin datos de precios. Las reglas:

- **Feriados de Inglaterra y Gales:**
  - Año Nuevo, Viernes Santo, Lunes de Pascua, primer y último lunes de mayo, último lunes de agosto, y Navidad y Boxing Day con sustitutos;
  - casos especiales: boda real del 2011-04-29, y el 2012-06-04 y 2012-06-05 (feriado de primavera trasladado y Jubileo).
  - Están probados contra fechas conocidas.
- **T** = el último día hábil de Londres del mes. **T−1** = el día hábil anterior.
- **Marcas** (sin excluir meses):
  - cuando el último día de semana del mes es feriado en el Reino Unido: 2004-05, 2009-08, 2010-05, 2011-04, 2013-03 y 2015-08;
  - cuando el último día hábil de NYSE difiere de T: 2009-08, 2011-04 y 2015-08;
  - los diciembres, por liquidez baja;
  - junio de 2013, por el informe de Bloomberg;
  - febrero de 2015, el primero con la ventana de 5 minutos.
- **Ambigüedad documentada:** la literatura dice "último día hábil" sin especificar qué calendario. Uso el de Londres porque el fix es en Londres. Los 3 meses en que Londres y NYSE difieren quedan marcados.

**Bloques (por fecha T):**

| Bloque | Meses | Período | Relación con la literatura |
|---|---|---|---|
| B0 | 11 | 2003-05 → 2004-03 | anterior a la muestra de Melvin y Prins (fuera de muestra "hacia atrás") |
| B1 | 117 | 2004-04 → 2013-12 | **estudiado por Melvin y Prins** → solo sirve para **replicación** |
| B2 | 13 | 2014-01 → 2015-01 | posterior a la muestra publicada, ventana de 1 min |
| B3 | 11 | 2015-02 → 2015-12 | ventana de 5 min |
| 2016+ | — | — | **PROHIBIDO** (contaminado; ver el registro de contaminación) |

- **N esperado por par:** 152 meses, de los cuales **35 son independientes de la literatura** (B0 + B2 + B3). Total para los dos pares: 304 observaciones, muy correlacionadas.
- **Exclusiones posibles:** meses con huecos de datos en la hora de 15:00 a 16:00. Hoy no se pueden saber sin abrir los datos. El N efectivo solo puede bajar.

## 4. Separación de períodos y contaminación

- **2003–2015 no es una muestra limpia para C1.** El bloque B1 (117 de 152 meses) es la muestra de Melvin y Prins: su resultado positivo ya es conocido. Usar B1 solo puede ser una **replicación** del trabajo publicado, no una confirmación independiente.
- B0, B2 y B3 no fueron estudiados por esta literatura. B3 tiene además un régimen institucional distinto (ventana de 5 min, 2015). Mezclarlo con B0 y B2 supone que el efecto sobrevivió al cambio; eso es justamente lo que está en duda.
- Respecto de nuestro proyecto: en el FX de 2003–2015 no corrió ninguna fábrica, así que no hay contaminación propia. Las fábricas usaron FX H1 solo desde 2016.
- **2016 en adelante está prohibido**, y con él la única muestra post-reforma grande.

## 5. Potencia y MDE teórico (sin datos propios)

Archivo `mde_c1.txt`, generado por `calendario_mde_c1.py`.

**Tres magnitudes separadas:**

1. **Efecto de la literatura:** R² = 0,03 en el panel del WP, o sea |ρ| ≈ 0,173 (β = −0,0142). Es un panel de 10 monedas. **No hay resultados por moneda publicados para EUR ni GBP.**
   - Corrección por publicación (McLean y Pontiff, 2016, *J. Finance*): las anomalías publicadas pierden alrededor de un 26 % fuera de muestra y un 58 % después de publicarse.
   - Con eso, el efecto esperado en datos nuevos es |ρ| ≈ 0,07–0,13.
2. **Efecto económicamente necesario:** **no se puede determinar hoy.**
   - El movimiento esperado por la literatura es β × (rendimiento relativo del mes). Con 10 % de diferencia es de 14 pb, y con diferencias típicas de pocos puntos porcentuales, de algunos pb.
   - El costo de ida y vuelta en EURUSD y GBPUSD a las 15:00–16:00 de un fin de mes (spread más comisión más deslizamiento cerca del fix) es **desconocido** para FundedNext. C6 medirá el spread cotizado, pero no el deslizamiento.
   - Conclusión: **no se puede declarar operable.** A priori, la magnitud esperada es del mismo orden que el costo.
3. **MDE de nuestro diseño:**
   - Una sola prueba primaria, de una cola, con α = 0,01 (estándar del proyecto, sin pruebas adicionales en el presupuesto) y potencia del 80 %.
   - Transformación de Fisher, con N efectivo = 2M / (1 + ρ_pares) para los dos pares correlacionados.
   - La correlación entre pares (ρ_pares) es un **supuesto**: se prueba con 0,5, 0,7 y 0,8, sin estimarla con datos.

| Muestra | Meses | MDE \|ρ\| | MDE / efecto publicado | MDE / efecto −26 % | MDE / efecto −58 % |
|---|---|---|---|---|---|
| **Independiente (B0 + B2 + B3)** | 35 | 0,45 – 0,48 | **2,57 – 2,80** | 3,5 – 3,8 | 6,1 – 6,7 |
| Solo replicación (B1) | 117 | 0,25 – 0,27 | 1,45 – 1,58 | 1,96 – 2,14 | 3,5 – 3,8 |
| Todo 2003–2015 | 152 | 0,22 – 0,24 | 1,27 – 1,39 | 1,72 – 1,88 | 3,0 – 3,3 |
| Post-reforma (B3) | 11 | 0,73 – 0,78 | 4,2 – 4,5 | 5,7 – 6,1 | 10,0 – 10,7 |

## 6. Recomendación: ARCHIVAR C1 COMO NO TESTEABLE

- **Como prueba independiente** (B0 + B2 + B3, los únicos meses que la literatura no miró), el MDE es **2,6 a 2,8 veces el efecto publicado**, incluso sin descontar el sesgo de publicación. Supera el umbral de 2× fijado por JARVIS en todos los supuestos.
- **Usar todo 2003–2015** bajaría la razón a 1,3–1,4, pero el 77 % de esos meses es la muestra original. Un resultado positivo sería en su mayor parte la misma evidencia ya publicada, no una confirmación. Además, con la contracción post-publicación esperada, la razón vuelve a superar 2 (3,0–3,3).
- **La confirmación prospectiva** (punto 7 del plan de MISSION_002) daría unos 12 meses por año, con dos pares correlacionados. Llegar al MDE del bloque de replicación llevaría alrededor de 10 años.
- **Regla aplicada:** no se modifican la hipótesis, la ventana, los instrumentos ni el período para conseguir potencia. **Se recomienda ARCHIVAR C1 COMO NO TESTEABLE.**

Si JARVIS considera que una **replicación** declarada en B1 tiene valor propio, sería un estudio distinto: confirmaría la literatura, no validaría una estrategia operable. Requiere una autorización nueva y no cambia la recomendación sobre C1 como hipótesis de rentabilidad.

## 7. Entregables que NO se produjeron, y por qué

- **El preregistro final (`PREREGISTRO_C1.md`) y el script de investigación con sus pruebas** no se redactaron. La autorización dice "No avanzar al preregistro final hasta que esta correspondencia esté revisada y sea inequívoca", y la correspondencia no lo es (punto 1.3, ec. 12). Además, la recomendación es NO TESTEABLE. Escribirlos ahora sería trabajo que se descartaría o que fijaría una especificación dudosa.
- **Lo que sí se produjo**, todo sin precios:
  - `calendario_mde_c1.py`, que hace el calendario y el MDE;
  - `test_calendario_mde_c1.py`, con 16 pruebas (reglas de feriados, bloques, Fisher, determinismo y ausencia de acceso a precios o a la red), todas OK, con la salida en `salida_test_c1.txt`;
  - `salida/calendario_c1.csv` y `salida/mde_c1.txt`.

## 8. Registro de decisiones y limitaciones (append-only)

| # | Decisión o limitación |
|---|---|
| 1 | Especificación de referencia: WP 2013 (texto completo). La publicada 2015 solo se conoce por fragmentos. Ec. (12) no disponible; no se compró el artículo. |
| 2 | Señal de par = β·(r_EQ,país − r_EQ,US), β < 0. Equivalencia derivada del panel demeaned del WP con β común. No vale para la ec. (12) si α_i difiere entre países. |
| 3 | Ambigüedades sin resolver: inicio del rendimiento mensual ("primer día del mes" o "T−1 del mes anterior"); índice de precio o de retorno total; proxy gratuito para TOTMK. |
| 4 | Calendario: T = último día hábil de Londres. Los meses con discrepancias entre calendarios se marcan, no se excluyen. |
| 5 | Bloques B0, B1, B2 y B3 según la literatura y la reforma de 2015. B1 = solo replicación. 2016+ prohibido. |
| 6 | MDE: α = 0,01 una cola, potencia del 80 %, Fisher, N_ef = 2M/(1+ρ_pares), ρ_pares ∈ {0,5; 0,7; 0,8} supuesto. Sin volatilidades ni resultados propios. |
| 7 | Resultado: independiente → MDE/efecto = 2,6–2,8 > 2 → **NO TESTEABLE**. |
| 8 | No se descargaron, abrieron ni analizaron precios. No se usó MT5. No se tocó C6. Sin compras. |

## 9. Referencias

- Melvin, M. y Prins, J. (2015). Equity hedging and exchange rates at the London 4 p.m. fix. *Journal of Financial Markets* 22, 50–72.
- Melvin, M. y Prins, J. (2013). Equity hedging and exchange rates at the London 4pm Fix. Working paper, Third FX Workshop, ECB, dic. 2013.
- Ito, T. y Yamada, M. (2017). Did the reform fix the London fix problem? NBER WP 23327.
- Evans, M. D. D. (2018). Forex trading and the WMR Fix. *Journal of Banking & Finance* 87, 233–247.
- FCA (2019). Occasional Paper 46: Fixing the Fix? Assessing the effectiveness of the 4pm Fix.
- BIS (2015-02-13). Discurso "FX benchmarks". WM/Reuters, presentación en el ECB FXCG, 2015-11-12.
- McLean, R. D. y Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance* 71(1), 5–32.
- Cobertura declarada de Dukascopy: dukascopy-node.app (EURUSD) y tickstory.com (fechas de inicio).
