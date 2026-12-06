# MISSION_002 — Discovery de ventajas económicas independientes (PROPUESTA, sin ejecutar)

Estado: **PROPUESTA.** No se bajó ningún dato, no se corrió ningún backtest y no se miró ningún precio para escribirla.
Espera la autorización de JARVIS para elegir y preregistrar la primera hipótesis.

Principio: buscar **mecanismos económicos plausibles**, definidos antes de ver datos, que sobrevivan a costos reales, incertidumbre, cambios de régimen y validación independiente. Que una idea sea popular (SMC, CRT, ICT, breakout, reversión) no cuenta como evidencia.

## 1. Lo que ya sabemos (punto de partida honesto)

- **Investigación previa (≈ 128 M configuraciones):** ninguna familia mostró ventaja después de costos (`REGISTRO_INVESTIGACION_128M.md`).
- **Mission 001:**
  - H1, H2 y H4 quedaron archivadas por falta de muestra verificable;
  - H3 no aprobó;
  - H5 no tuvo datos.
- **Patrón repetido:** los bordes brutos chicos (+0,05 a +0,15R) desaparecen con el spread y la comisión de un CFD minorista. **Cualquier candidato tiene que mostrar, antes de mirar datos, por qué su efecto esperado supera el costo.**
- **Datos limpios** (`REGISTRO_CONTAMINACION_DATOS.md`):
  - el intradía 2003–2015 de Dukascopy no se usó; falta verificar su cobertura por instrumento (solo calidad);
  - 2016–2026 está contaminado para las familias ya probadas;
  - **la única confirmación limpia es prospectiva.**

## 2. Estructura propuesta

```
mission_002/
  00_LEEME.md                       objetivo, reglas y estado de cada hipótesis
  REGISTRO_EXPERIMENTOS.txt         append-only: fecha · archivo · sha256 · qué se hizo · si se miraron resultados
  REGISTRO_CONTAMINACION.md         copia viva por hipótesis (qué períodos e instrumentos quedan vistos)
  candidatos/                       fichas de mecanismos (sección 3), sin datos
  preregistros/H2xx_v1.md           los 15 puntos de JARVIS, congelados con hash ANTES de bajar datos de evaluación
  datos/                            solo controles de calidad (cobertura, huecos, spread, reloj); nada de retornos
  discovery/                        solo si el preregistro lo prevé, en el bloque de discovery
  validacion/                       una ejecución por hipótesis y versión de script autorizada
  prospectivo/                      registro diario de señales y precios hipotéticos (MT5 en solo lectura, sin órdenes)
  cierre/                           informe de cierre de cada hipótesis, positivo, negativo o inconcluso
```

## 3. Mecanismos candidatos

Cada ficha indica: fundamento, predicción falsable, datos necesarios, estado de contaminación, potencia aproximada, costos y compatibilidad con una cuenta de fondeo. **Son líneas de investigación, no hipótesis aprobadas.** Las citas son de memoria y hay que verificarlas antes de preregistrar.

### C1. Flujos de cobertura en el fixing de Londres de fin de mes (FX)

- **Fundamento:** los gestores internacionales rebalancean la cobertura cambiaria de sus carteras de acciones al fixing WM/Reuters de las 16:00 de Londres del último día hábil del mes. Si las acciones de EE. UU. subieron más que las extranjeras, los extranjeros tienen que vender USD para cubrir el exceso. Es un flujo predecible y no informativo (Melvin y Prins, 2015, *J. Financial Markets*).
- **Predicción falsable:** en el último día hábil del mes, entre las 15:00 y las 16:00 de Londres, el USD se mueve en contra del signo del rendimiento relativo del mes (S&P 500 contra índice extranjero). La media condicional por mes es distinta de 0 en la dirección prevista.
- **Datos:**
  - Dukascopy M1 BID/ASK de EURUSD, GBPUSD, USDJPY y AUDUSD (gratis);
  - índices diarios para el rendimiento relativo (gratis).
- **Contaminación:** 2003–2015 limpio. En 2016–26, las fábricas escanearon señales por hora en FX H1, pero no condicionadas al rendimiento mensual. Contaminación moderada.
- **Potencia:** unidad = mes (12 por año y por par; los pares están correlacionados). 2003–2015 da unos 156 meses. Solo se detectan efectos grandes.
- **Costos y fondeo:** operación intradía de 1 hora, compatible con fondeo. Riesgo: el efecto puede ser de pocos pips, del orden del spread. También pudo haberse debilitado después del escándalo del fixing (2013–15) y del cambio de ventana del fixing en 2015.

### C2. Patrones de USD alrededor de los fixings, todos los días (FX)

- **Fundamento:** la demanda de USD se concentra antes de los fixings diarios y revierte después. Es presión de liquidez de participantes que operan al precio del fixing (Krohn, Mueller y Whelan, 2024, *J. Finance*, "Foreign exchange fixings and returns around the clock"; **verificar cita**).
- **Predicción falsable:** rendimiento del USD positivo en la ventana previa a un fixing y negativo en la posterior, con un signo y una ventana fijados antes de mirar datos.
- **Datos:** Dukascopy M1 de los pares mayores.
- **Contaminación:** **alta en 2016–26.** R-F2 encontró "vender EURUSD/GBPUSD/AUDUSD/USDCAD a las 15:00 NY", con un borde de unos +0,013R, demasiado chico. Es una familia cercana. Solo 2003–2015 serviría.
- **Potencia:** unidad = día, unos 250 por año. Buena potencia.
- **Costos y fondeo:** **lo más probable es que el efecto quede por debajo del costo.** La evidencia previa (+0,013R) ya lo sugiere. Prioridad baja salvo que el preregistro demuestre un tamaño suficiente.

### C3. Deriva previa al anuncio del FOMC (índices de acciones)

- **Fundamento:** las acciones de EE. UU. tuvieron rendimientos anormales en las 24 h previas a los anuncios programados del FOMC. La explicación propuesta es una prima por resolución de incertidumbre (Lucca y Moench, 2015, *J. Finance*).
- **Predicción falsable:** el rendimiento de US500/NDX entre las 14:00 NY del día anterior y las 13:55 NY del día del anuncio es mayor que en días comparables.
- **Datos:** Dukascopy M1 de índices CFD (cobertura previa a 2016 por verificar) o series diarias e intradía alternativas.
- **Contaminación:** H3 usó las fechas FOMC 2018–22, pero solo la ventana 13:59–15:55 del oro. La ventana previa del índice no se miró. La literatura posterior reporta que el efecto **se debilitó después de 2015**, y eso ya está publicado.
- **Potencia:** unidad = reunión, 8 por año. **Potencia muy baja:** 2003–2015 da unas 104 reuniones, MDE grande.
- **Costos y fondeo:** requiere mantener la posición overnight (swap) y exponerse a un salto en el anuncio si no se cierra antes. Compatible solo si se cierra antes de las 14:00.

### C4. Fin y comienzo de mes: necesidad de liquidez institucional (índices)

- **Fundamento:** los pagos institucionales de fin de mes generan ventas antes y compras después del cambio de mes (Etula, Rinne, Suominen y Vaittinen, 2020, *Rev. Financial Studies*, "Dash for Cash"; antecedente: Lakonishok y Smidt, 1988).
- **Predicción falsable:**
  - rendimiento medio de US500 en los últimos días hábiles del mes menor que en el resto;
  - rendimiento entre el último día y el tercer día del mes siguiente mayor que en el resto;
  - ventanas fijadas antes de mirar datos.
- **Datos:** series diarias largas de índices (gratis) e intradía de Dukascopy para la ejecución.
- **Contaminación:** baja. Las fábricas no condicionaron al calendario mensual.
- **Potencia:** unidad = mes, unos 12 por año. Con daily desde 1990 hay unos 300 meses, potencia moderada.
- **Costos y fondeo:** son posiciones de varios días, con swap y riesgo de gap. Los límites de pérdida diaria y total de una cuenta de fondeo vuelven esto difícil. Es más un efecto de investigación que una estrategia de fondeo.

### C5. Rendimiento overnight contra intradía (índices)

- **Fundamento:** el rendimiento de las acciones se concentra en la noche, mientras que el intradía tiende a ser nulo o negativo, por presiones distintas entre clientelas (Lou, Polk y Skouras, 2019, *J. Financial Economics*).
- **Predicción falsable:** el rendimiento cierre → apertura de US500 es mayor que el de apertura → cierre.
- **Datos:** series diarias con apertura y cierre (gratis).
- **Contaminación:** baja para esta pregunta.
- **Potencia:** unidad = día, alta.
- **Costos y fondeo:** **el swap overnight de un CFD probablemente se come el efecto.** Hay que verificar el costo real de FundedNext antes de preregistrar. Prioridad baja.

### C6. Estudio de costos de ejecución de FundedNext (infraestructura, no rentabilidad)

- **Fundamento:** toda hipótesis depende de cuánto cuesta operar. El patrón de Mission 001 y de la investigación previa es que el costo decide.
- **Pregunta:** distribución del spread real y del slippage por minuto del día, por instrumento y alrededor de eventos, medida en FundedNext de forma prospectiva y en solo lectura.
- **Predicción falsable:** no aplica; es una medición. Sirve para fijar costos en los preregistros futuros, en lugar de suponerlos.
- **Datos:** export M1 de MT5 en solo lectura (columna de spread), desde una fecha de inicio en adelante. El slippage real requiere el historial de órdenes, que no existe sin operar: declarado como no medible.
- **Contaminación:** ninguna, porque es prospectivo y no mide retornos de una regla.

### Descartados o no prioritarios

- **Momento de series temporales (Moskowitz, Ooi y Pedersen, 2012):** fundamento sólido, pero unidad mensual, multi-activo y tenencia larga. No encaja con los límites de una cuenta de fondeo.
- **Patrones intradía SMC/ICT/CRT/FVG/ORB, barridos de liquidez, VWAP:** ya probados en la investigación previa sin ventaja. No se repiten sin un mecanismo nuevo.

## 4. Riesgos de sesgo y contaminación

| Riesgo | Cómo se controla |
|---|---|
| Elegir el candidato que "se ve bien" porque ya miramos datos parecidos | La elección se basa solo en fundamento, potencia y costos (esta tabla), nunca en resultados. Se registra con hash antes de bajar datos de evaluación. |
| Literatura con sesgo de publicación, o efectos que desaparecen después de publicarse | La predicción incluye el período posterior a la publicación. El efecto esperado se estima a la baja (la mitad del publicado). |
| Contaminación por familias cercanas (C2 contra R-F2) | Cada hipótesis lista qué períodos están vistos para su familia (`REGISTRO_CONTAMINACION_DATOS.md`). |
| Datos viejos (2003–2015) con otra microestructura | Los costos del período se miden con su propio BID/ASK. La confirmación prospectiva usa los costos actuales. |
| Pruebas múltiples dentro de Mission 002 | Presupuesto fijo de hipótesis confirmatorias declarado de antemano, con corrección Holm sobre ese total. |
| Potencia insuficiente (como H1, H2 y H4) | No se preregistra una hipótesis si su MDE, con el N disponible, supera claramente el efecto esperado. Se declara NO TESTEABLE antes de mirar. |
| Look-ahead | Las variables condicionantes (por ejemplo, el rendimiento mensual en C1) se calculan con datos disponibles antes de la entrada. Se verifica con pruebas unitarias. |
| Survivorship | Instrumentos y fechas fijados desde fuentes oficiales, incluidos los días faltantes como NO EVALUABLE. |
| Optimización encubierta (cambiar ventanas u horarios después de ver datos) | Script registrado con hash. Cualquier cambio requiere una versión nueva, aprobada antes de ejecutar. Las sensibilidades se informan todas. |

## 5. Plan de preregistro y validación

1. **Selección (JARVIS):** elegir uno o dos candidatos, solo con la tabla anterior.
2. **Verificación de factibilidad, sin resultados:** cobertura y calidad de los datos del bloque previsto (como D6); costo real del instrumento; N esperado y MDE. Si el MDE es más del doble del efecto esperado, se archiva como NO TESTEABLE sin mirar.
3. **Preregistro:** los 15 puntos de JARVIS, congelados con hash, incluidos el escenario de costos del veredicto y el presupuesto de pruebas múltiples.
4. **Script registrado** con pruebas unitarias sintéticas (contabilidad, holdout, NO TRADE / NO EVALUABLE), como en H3 v4.
5. **Discovery** (opcional y solo si el preregistro lo prevé): bloque histórico limpio inicial, por ejemplo 2003–2009, con un presupuesto fijo de variantes. Si la regla sale directamente de la literatura, se omite.
6. **Validación histórica:** un solo bloque posterior limpio (por ejemplo, 2010–2015), con una única ejecución autorizada.
7. **Confirmación prospectiva:** desde la fecha del preregistro, registro diario de señales y precios hipotéticos con MT5 en solo lectura, sin órdenes, durante un N fijado de antemano. Es la única confirmación independiente real.
8. **Cierre:** informe de cada hipótesis, positivo, negativo o inconcluso, con el mismo formato que el de H3.

**Criterios de aprobación** (no alcanza con PF, win rate ni beneficio neto):
- expectativa neta e intervalo de confianza;
- p corregido;
- estabilidad por subperíodos;
- drawdown;
- sensibilidad a costos (cuánto costo adicional soporta);
- capacidad de ejecución.

## 6. Restricciones que siguen vigentes

- MT5 solo en lectura; sin envío de órdenes ni cuentas de fondeo reales.
- Riesgo de investigación del 1 %, sin autorización para operar.
- Sin compras de datos ni servicios sin autorización.
- Holdout 2025+ cerrado.
- Ninguna optimización después de ver resultados.

## 7. Recomendación para la primera elección

Por orden, solo según fundamento, contaminación, potencia y costos:

1. **C6** (costos de FundedNext): no busca rentabilidad, pero cualquier hipótesis futura lo necesita. Es prospectivo y no contamina nada.
2. **C1** (fixing de fin de mes): mecanismo concreto y bien documentado, 2003–2015 limpio, intradía compatible con fondeo. Su riesgo principal es que el efecto quede por debajo del costo, y eso se verifica antes de mirar.
3. **C4** (fin de mes en índices): sólido y con baja contaminación, pero difícil de operar con las reglas de una cuenta de fondeo.

Expectativa honesta: la mayoría de las anomalías documentadas son chicas frente al costo de un CFD minorista. **Lo más probable es que ninguna sobreviva**, y eso también es un resultado válido del laboratorio.
