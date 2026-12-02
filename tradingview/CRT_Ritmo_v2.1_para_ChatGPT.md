# CRT Ritmo v2.1 · Paquete final para revisión

Contenido: (1) qué es la estrategia, (2) cambios técnicos de v2.1, (3) resultados de TradingView, (4) auditoría estadística histórica, (5) conclusión, (6) código completo en Pine Script v6.
Estado: **compila y funciona en TradingView** (probado en OANDA:XAUUSD, H1 y 15m).

## 1. Estrategia (reglas congeladas)
- **Idea:** "un CRT diario cada semana, un CRT de 4H cada día". El CRT diario activo da la dirección; un CRT de 4H a favor del diario es la señal.
- **CRT:** la vela 2 barre un extremo de la vela 1 sin pasar el otro y cierra dentro del rango.
  - Objetivo: el extremo opuesto.
  - Invalidación: cierre más allá de la mecha de la vela 2.
- **Filtros:**
  - Oro: solo velas clave (la vela 2 de 4H abre a las 1, 5 o 9 de Nueva York).
  - Calidad: la mecha de la vela 2 no se pasa del CRT H/L más de 1/3 del rango.
  - BTC: solo el primer 4H a favor de cada CRT diario.
- **Entradas:** al cierre de la vela 2, o límite (oro 25%, BTC 50% del camino hacia la mecha; validez 8 h).
- **Stop:** la mecha de la vela 2 (Liquidez).
- **Gestión 50/50:** 50% en TP2 (extremo opuesto del 4H), stop a la entrada (BE) y 50% hasta el TP3 (objetivo del CRT diario).
- **Costos por defecto:** oro 0,40 USD ida y vuelta; BTC 0,10%.
- **Datos de temporalidades mayores:** `request.security` con `[1]`/`[2]` + `lookahead_on`, solo velas cerradas.
- **Sesiones:** oro con la vela diaria de OANDA (17:00 NY); BTC con 00:00 UTC. Coinciden con los estudios.

## 2. Cambios técnicos de v2.1 (sin cambiar la estrategia)
- **Reglas intrabar conservadoras:**
  - llenado + stop en la misma vela → −1R;
  - llenado + TP2 → **ambigua**, queda fuera de los resultados;
  - stop + TP2 → −1R;
  - TP2 + vuelta a la entrada → BE (½·R2);
  - TP2 + TP3 sin tocar la entrada → TP3;
  - BE + TP3 → BE.
- **Estructura:** objetivo e invalidación en la misma vela cuenta como ✗. Los CRT se resuelven solo con vela cerrada.
- **Estadísticas:** separadas por modalidad (cierre y límite), con cada operación independiente: ejecutadas, no ejecutadas, ambiguas, abiertas y censuradas. Si hay censuradas, el panel avisa "muestra incompleta".
- El gráfico dibuja solo el último trade; las estadísticas siguen todas las operaciones.

## 3. Resultados recientes de TradingView (OANDA XAUUSD H1, ~47 semanas, solo totales del panel)
| | Ops | Gana | Ø neto | Acumulado | PF | DD | IC95 mínimo* |
|---|---|---|---|---|---|---|---|
| Cierre de la vela 2 | 18 | 50% | +0,26R | +4,7R | 1,5 | 4,3R | [−0,41; +0,93] |
| Límite 25% | 14 (4 no ejecutadas, 0 ambiguas) | 36% | +0,45R | +6,4R | 1,67 | 5,3R | [−0,77; +1,67] |

\*La DE se acota a partir del panel (G/P, Ø y PF), suponiendo ganadoras iguales. Es un mínimo: el intervalo real es más ancho.
**Este período no es fuera de muestra:** 2026 se usó en el desarrollo.

## 4. Auditoría histórica (réplica en Python de v2.1 · Dukascopy BID 1H · oro 2016–2026 · BTC 2019–2026)
| Activo · entrada | n | Ø bruto | Ø neto | DE | IC95 | IC95 2023–26 | Bootstrap por CRT D: P(Ø>0) |
|---|---|---|---|---|---|---|---|
| Oro · cierre | 223 | +0,10 | **−0,05** | 1,88 | [−0,30; +0,20] | [−0,54; +0,30] | 33% |
| Oro · límite 25% | 176 | +0,19 | **−0,03** | 2,52 | [−0,40; +0,34] | [−0,88; +0,56] | 42% |
| BTC · cierre | 326 | +0,15 | **−0,09** | 1,85 | [−0,29; +0,11] | [−0,39; +0,18] | 18% |
| BTC · límite 50% | 210 | +0,50 | **−0,02** | 3,57 | [−0,51; +0,46] | [−0,89; +0,25] | 44% |

**Hallazgos:**
- **Dependencia:**
  - Oro: 26% de las operaciones comparten CRT diario, con correlación −0,23 (sin efecto en el error estándar). Por día CRT: Ø +0,006.
  - BTC: 1 operación por CRT diario.
- **Tiempo:**
  - Oro por año: de −0,60 a +0,57; Ø positivo en 40% de los trimestres. 2026 es el mejor año del oro desde 2019 (+0,57).
  - BTC: 2026 es su peor año (−0,82).
  - La volatilidad alta es el mejor tercio en los cuatro casos. Es solo descriptivo y no se usa como filtro.
- **Riesgo:**
  - Racha máxima de pérdidas: 11–16. Drawdown histórico: 40–60R.
  - En un año: P(DD ≥ 10R) = 28–34% en el oro y 70–86% en BTC.
  - Muy pocas operaciones grandes explican el resultado: 56% de las del oro al cierre son stops.
- **Entradas sobre las mismas señales:**
  - Hay **selección adversa**: las órdenes límite que no se llenan dejan pasar las mejores señales (oro +0,97R, BTC +0,71R).
  - En las que se llenan con las dos, la límite mejora +0,26R (oro) y +0,52R (BTC).
  - **Por oportunidad, las dos entradas dan lo mismo** (oro −0,05 / −0,02; BTC −0,09 / −0,02).
- **Costos:**
  - Incluido: un costo fijo de ida y vuelta (0,15–0,52R por operación).
  - Faltan: spread variable y ASK (solo hay datos BID), deslizamiento (0,10R por stop resta unos 0,05R), swaps (sin datos de tasa; tenencia mediana 3–5 h) y la realidad del llenado límite (se supone que tocar = llenar).
  - **Todo lo que falta juega en contra.**
- **Sesgo de selección:** velas clave, barrido < 1/3, primer 4H, profundidad de la límite y gestión 50/50 se eligieron sobre los mismos datos 2016–2026, entre decenas de variantes. El corte de 2023 se definió después de mirar. **No queda ningún dato histórico independiente.**
- **Sesgo de anticipación en el código (no corregido):**
  - La alineación con el diario usa el máximo, mínimo y cierre de la misma vela de 1H en la que se detecta la señal de 4H.
  - En tiempo real esas señales dan alerta; en el historial quedan fuera, y casi todas fueron pérdidas: oro 8 señales, Ø −0,80R; BTC 16 señales, Ø −0,99R.
  - Incluyéndolas: oro al cierre ≈ −0,076R y BTC al cierre ≈ −0,136R.
- **Tamaño de muestra necesario para demostrar una ventaja** (DE ≈ 1,9): +0,25R requiere ~220 operaciones (~10 años de oro); +0,10R requiere ~1.400.

## 5. Conclusión
**Se puede afirmar:**
- Con costos, el expectancy histórico es cercano a cero o negativo en las cuatro combinaciones, y todos los IC95 incluyen el cero.
- Antes de costos es positivo: los costos y la selección adversa se lo comen.
- Con 0,5% de riesgo, un drawdown de 10R (−5%) en un año es normal.
- El historial del indicador es algo optimista: faltan costos y hay anticipación en la alineación.

**No se puede afirmar:**
- Que haya una ventaja estadística, ni en el histórico ni en el resultado reciente de TradingView.
- Que 2026 represente el futuro.
- Que exista una validación fuera de muestra limpia.
- Que algún horario o régimen sea mejor.

**Decisión:**
- El indicador se usa como mapa (dirección, objetivos y niveles); la ejecución la hace el trader en temporalidad baja.
- Riesgo de 0,5% o menos por operación, con las reglas congeladas.
- Validación solo con operaciones futuras registradas en tiempo real (la planilla). Se reevalúa con 40–50 operaciones, sabiendo que esa cantidad todavía no alcanza para demostrar una ventaja de +0,25R.

**Pregunta para el revisor:** ¿ves algún error de lógica, de cálculo o algún sesgo que no se haya considerado?

## 6. Código completo · CRT Ritmo v2.1 (Pine Script v6)
```pine
//@version=6
// ═══════════════════════════════════════════════════════════════════════
//  CRT Ritmo v2 · "Un CRT diario cada semana, un CRT de 4H cada día"
//  Solo indicador: dibuja niveles y mide. No ejecuta operaciones.
//
//  Reglas (sin cambios respecto de v1):
//  · CRT diario = dirección. CRT de 4H a favor del diario = señal.
//  · XAUUSD: solo velas clave (vela 2 de 4H abre 01/05/09 h de Nueva York).
//  · Calidad: la mecha de la vela 2 no se pasa del CRT H/L más de 1/3 del rango.
//  · BTC: solo el primer CRT de 4H alineado de cada CRT diario (definición elegible).
//  · Niveles: Liquidez (SL), Entrada 2 (cierre vela 2), Entrada límite (oro 25% / BTC 50%),
//    TP1 = 50% exacto del rango, TP2 = extremo opuesto, TP3 = objetivo del CRT diario.
//  · Gestión: 50% en TP2 → stop a la entrada (BE) → 50% a TP3.
//
//  Qué cambia en v2 (auditoría):
//  · Estadística de OPERACIONES separada de la estructural, solo con señales válidas.
//  · Cada operación tiene su propio estado (varias abiertas a la vez), para entrada al
//    cierre y para entrada límite (con fill real: si el precio no toca el nivel, NO cuenta).
//  · Resultado 50/50 ponderado (−1R · ½·R2 · ½·R2 + ½·R3), costos descontados.
//  · Conservador: si en la misma vela de H1 se tocan stop y objetivo → stop.
//  · Guardas na en todos los objetos dibujados. Alertas al confirmarse la vela HTF.
//
//  Revisión intrabar (v2.1), siempre a favor de NO contar lo que no se puede demostrar:
//  · Límite: si la vela del fill también toca el TP2, no se sabe si el TP2 vino antes (orden
//    cancelada) o después (ganancia) → la operación se cuenta como "ambigua", fuera de resultados.
//    Si la vela del fill toca el stop → −1R.
//  · 50/50: si la vela que toca el TP2 también vuelve a la entrada → BE (½·R2), aunque la vuelta
//    pudo ser anterior al TP2 (entonces el BE todavía no regía): es pesimista a propósito.
//    TP2 y TP3 en la misma vela sin tocar la entrada → TP3 (el TP3 está más allá del TP2: el precio
//    pasó primero por el TP2). Con entrada al cierre, la primera vela abre ≈ en la entrada, así que
//    un TP2 en esa misma vela casi siempre termina en BE.
//  · Estructura: objetivo y cierre más allá de la mecha en la misma vela → cuenta como ✗ (ambiguo),
//    igual que la simulación (misma vela stop y objetivo → stop). Se resuelve solo con vela cerrada.
//  · Operaciones descartadas por memoria o todavía abiertas se informan por modalidad: los
//    resultados son de una muestra incompleta cuando hay alguna.
//
//  Datos HTF: request.security con [1]/[2] + lookahead_on = solo velas HTF cerradas (no repinta).
//  Sesiones: la vela diaria es la del proveedor del gráfico (OANDA oro: cierre 17:00 NY;
//  cripto: 00:00 UTC). Las horas clave se calculan en America/New_York (horario de verano incluido)
//  y se muestran convertidas a America/Argentina/Buenos_Aires.
//  Límites: backtest con velas del gráfico (H1): no se sabe el orden dentro de cada vela; un toque
//  del límite no garantiza el fill real; las operaciones del mismo CRT diario están correlacionadas.
// ═══════════════════════════════════════════════════════════════════════
indicator("CRT Ritmo v2 · Diario cada semana, 4H cada día", "CRT Ritmo v2", overlay = true, max_labels_count = 400, max_lines_count = 150, max_boxes_count = 50)

// ───────────────────────── Ajustes ─────────────────────────
string G0 = "Modo"
string modo   = input.string("Oro · velas clave (limpio)", "Modo", options = ["Oro · velas clave (limpio)", "Personalizado"], group = G0, tooltip = "Oro · velas clave (limpio): solo CRT de 4H cuya vela 2 abre a la 1, 5 o 9 de NY (3, 7 y 11 h AR), sin puntos de no alineados, sin 50%, sin Asia ni objetivo semanal, y con las velas clave sombreadas. En 11 años de oro fueron los CRT más estables. Personalizado: usa los ajustes de abajo.", display = display.none)
bool   sombra = input.bool(true, "Sombrear velas clave (3 · 7 · 11 h AR)", group = G0, display = display.none)
string G1 = "Reglas"
string vig       = input.string("Hasta objetivo o invalidación", "Vigencia del CRT (plan)", options = ["Hasta objetivo o invalidación", "Solo durante la vela 3"], group = G1, tooltip = "Define hasta cuándo un CRT cuenta como 'activo' para el plan. La estadística siempre sigue cada CRT hasta objetivo o invalidación.", display = display.none)
bool   soloClaveIn = input.bool(false, "Solo CRT de 4H en velas clave (1 · 5 · 9 NY)", group = G1, tooltip = "La vela 2 del CRT de 4H tiene que abrir a la 1, 5 o 9 de Nueva York. Sirve en el oro (OANDA). En BTC las velas de 4H abren a otras horas: ahí el filtro se ignora solo.", display = display.none)
string filCal    = input.string("Auto (oro: barrido · BTC: barrido + 1er 4H)", "Filtro de calidad", options = ["Auto (oro: barrido · BTC: barrido + 1er 4H)", "Solo barrido", "Apagado"], group = G1, tooltip = "Descarta CRT de 4H alineados de peor calidad (en 10 años de datos): 1) barrido grande: la mecha de la vela 2 se pasa del CRT H/L más de 1/3 del rango (oro +0.08R → +0.16R sin ellos). 2) En BTC, solo el PRIMER 4H a favor de cada CRT diario (BTC +0.06R → +0.24R con los dos filtros). Resultados SIN costos y medidos sobre la misma muestra en la que se eligieron: con costos y fuera de muestra (2023-26) quedan cerca de 0. Los filtrados se ven en gris y no dan aviso.", display = display.none)
string primerDef = input.string("Primer alineado del CRT diario", "BTC · qué es 'primer 4H'", options = ["Primer alineado del CRT diario", "Primer alineado que pasa la calidad"], group = G1, tooltip = "Primer alineado del CRT diario: el primer CRT de 4H a favor del diario; si tiene barrido grande, ese CRT diario ya no da trade (definición de los estudios: +0.24R sin costos). Primer alineado que pasa la calidad: si el primero falla, vale el siguiente (+0.20R sin costos).", display = display.none)
string noAliIn     = input.string("Punto", "CRT de 4H no alineados", options = ["Punto", "Etiqueta", "Ocultar"], group = G1, tooltip = "Cómo se muestran los CRT de 4H que NO van con el diario. Siempre se cuentan en la estadística.", display = display.none)

string G2 = "Vista"
bool   verObjD = input.bool(true, "Objetivo del CRT diario", group = G2, display = display.none)
string tamD    = input.string("Chica", "Etiquetas CRT D", options = ["Muy chica", "Chica", "Normal"], group = G2, display = display.none)
string tam4    = input.string("Muy chica", "Etiquetas CRT 4H", options = ["Muy chica", "Chica", "Normal"], group = G2, display = display.none)
color  cUp     = input.color(#26A69A, "Alcista", inline = "c", group = G2, display = display.none)
color  cDn     = input.color(#EF5350, "Bajista", inline = "c", group = G2, display = display.none)
string etq     = input.string("Solo la última", "Etiquetas en el gráfico", options = ["Todas", "Solo la última", "Ninguna"], group = G2, tooltip = "Solo la última: deja únicamente la etiqueta del último CRT diario y la del último de 4H. Ninguna: gráfico limpio, solo líneas CRH · CRL.", display = display.none)
int    nMax    = input.int(80, "Marcas visibles (con 'Todas')", minval = 10, maxval = 300, group = G2, display = display.none)
string pModo   = input.string("Celular", "Panel", options = ["Celular", "Compacto", "Completo", "Oculto"], group = G2, display = display.none)
string posP    = input.string("Arriba derecha", "Posición del panel", options = ["Arriba derecha", "Abajo derecha", "Abajo izquierda", "Arriba izquierda"], group = G2, display = display.none)
string tamP    = input.string("Muy chico", "Tamaño del panel", options = ["Muy chico", "Chico", "Normal"], group = G2, display = display.none)
bool   borrarFin = input.bool(true, "Borrar operaciones terminadas", group = G2, tooltip = "Cuando un trade termina (toca el stop, el TP final, o vuelve a la entrada después del TP2) y cuando un CRT diario llega a su objetivo o se invalida, se borra del gráfico. Queda solo lo que está vivo.", display = display.none)

string G3 = "Rango del CRT (CRH · CRL)"
bool   verObjWIn = input.bool(true, "Objetivo del CRT semanal", group = G3, tooltip = "Línea del objetivo del CRT semanal activo (el destino de la semana). Suele estar lejos del precio: si no la ves, alejá el zoom.", display = display.none)
bool   verRD   = input.bool(true, "Rango del CRT diario", group = G3, tooltip = "Marca el máximo (CRH) y el mínimo (CRL) de la vela 1 del CRT diario activo. El extremo que es objetivo va más marcado.", display = display.none)
bool   verR4In   = input.bool(true, "Rango del CRT de 4H", group = G3, display = display.none)
bool   ver50In   = input.bool(true, "Línea 50% del rango", group = G3, display = display.none)
bool   txtR    = input.bool(true, "Texto CRH / CRL", group = G3, display = display.none)
string estR    = input.string("Puntos", "Estilo", options = ["Puntos", "Rayas", "Sólida"], group = G3, display = display.none)

string G5 = "Niveles de trade (CRT de 4H)"
string trMod  = input.string("4H alineado", "Mostrar niveles en", options = ["4H alineado", "Todo CRT de 4H", "Apagado"], group = G5, tooltip = "Dibuja sobre el CRT de 4H: Liquidez (SL), CRT H, CRT L, Entrada 1 (retesteo del extremo barrido), Entrada 2 (cierre de la vela 2), TP1 (50% del rango) y TP2 (extremo opuesto), con zonas de riesgo y beneficio. Solo niveles: la entrada la decidís vos.", display = display.none)
bool   trE1   = input.bool(false, "Marcar Entrada 1 (retesteo de CRT H / CRT L)", group = G5, tooltip = "En 2 años de datos (oro y BTC), esperar el retesteo del extremo barrido rindió PEOR que entrar al cierre de la vela 2: muchas veces el precio vuelve, sigue de largo y toca el stop. Por eso viene apagada.", display = display.none)
bool   trZon  = input.bool(true, "Zonas de riesgo / beneficio", group = G5, display = display.none)
bool   trTP3  = input.bool(true, "TP3 = objetivo del CRT diario", group = G5, tooltip = "En los CRT de 4H a favor del diario, marca el objetivo diario como TP3. En 11 años (oro en vela clave) y 8 años (BTC), la mejor gestión fue: 50% en TP2, mover el stop a la entrada y dejar el otro 50% hacia el objetivo diario. El objetivo diario se alcanza en ~1 de cada 4-5 operaciones.", display = display.none)
string trLim  = input.string("Auto (oro 25% · BTC 50%)", "Entrada límite", options = ["Auto (oro 25% · BTC 50%)", "25%", "50%", "Apagada"], group = G5, tooltip = "Orden límite en un retroceso hacia la mecha: el % es del camino entre el cierre de la vela 2 y la Liquidez. El stop sigue en la Liquidez, así que el riesgo baja y el R:R sube. En los datos: oro 25% (se llena ~75%), BTC 50% (se llena ~65%, lo que mejor rindió).", display = display.none)
color  cLiq   = input.color(#F9A825, "Liquidez", inline = "t", group = G5, display = display.none)
color  cEnt   = input.color(#29B6F6, "Entrada", inline = "t", group = G5, display = display.none)
color  cTP    = input.color(#3949AB, "TP", inline = "t", group = G5, display = display.none)

string G6 = "Sesión de Asia"
bool   verAsiaIn = input.bool(true, "Máximo y mínimo de Asia", group = G6, tooltip = "Rango de Asia (20:00 a 00:00 de Nueva York = 22:00 a 02:00 de Argentina). Es la liquidez que Londres y Nueva York suelen ir a buscar. Cuando el precio la barre, la etiqueta dice 'barrida'.", display = display.none)
string sesAsia = input.session("2000-0000", "Horario (hora de NY)", group = G6, display = display.none)
color  cAsia   = input.color(#AB47BC, "Color", group = G6, display = display.none)

string G7 = "Estadística de operaciones"
float  costoFijo = input.float(0.40, "Costo ida y vuelta (no cripto, en precio)", minval = 0, step = 0.05, group = G7, tooltip = "Spread + comisión de una operación completa, en unidades de precio. Oro: ~0.30–0.50 USD por onza según broker.", display = display.none)
float  costoPct  = input.float(0.10, "Costo ida y vuelta (cripto, en %)", minval = 0, step = 0.01, group = G7, tooltip = "Comisiones + spread + deslizamiento de una operación completa, en % del precio. Ej.: Binance futuros taker 0.05% × 2.", display = display.none)
int    limHoras  = input.int(8, "Validez de la orden límite (horas)", minval = 1, maxval = 48, group = G7, tooltip = "Si en este tiempo el precio no toca la entrada límite, o toca el TP2 antes, la operación cuenta como NO ejecutada.", display = display.none)

string GA = "Avisos (Crear alerta → 'Cualquier llamada a la función alert()')"
bool aD   = input.bool(true, "Nuevo CRT diario", group = GA, display = display.none)
bool a4   = input.bool(true, "CRT de 4H alineado con el diario", group = GA, display = display.none)
bool aRes = input.bool(false, "Resultado (objetivo / invalidación) de CRT D y 4H alineados", group = GA, display = display.none)

bool SOLO3 = vig == "Solo durante la vela 3"
float pctLim = trLim == "Apagada" ? na : trLim == "25%" ? 25.0 : trLim == "50%" ? 50.0 : syminfo.type == "crypto" ? 50.0 : 25.0

// Valores efectivos según el modo
bool   LIMPIO    = modo == "Oro · velas clave (limpio)"
bool   soloClave = LIMPIO or soloClaveIn
string noAli     = LIMPIO ? "Ocultar" : noAliIn
bool   verObjW   = LIMPIO ? false : verObjWIn
bool   verR4     = LIMPIO ? false : verR4In
bool   ver50     = LIMPIO ? false : ver50In
bool   verAsia   = LIMPIO ? false : verAsiaIn

// ───────────────────────── Utilidades ─────────────────────────
f(float x) =>
    str.tostring(x, format.mintick)

colDir(int d) =>
    d == 1 ? cUp : d == -1 ? cDn : color.new(chart.fg_color, 50)

flecha(int d) =>
    d == 1 ? "▲" : d == -1 ? "▼" : "•"

sz(string s) =>
    s == "Muy chica" ? size.tiny : s == "Chica" ? size.small : size.normal

// Día de la semana (lunes = 0 … domingo = 6) en hora de NY
diaIdx(int t) =>
    (dayofweek(t, "America/New_York") + 5) % 7

diaNom(int i) =>
    i == 0 ? "lun" : i == 1 ? "mar" : i == 2 ? "mié" : i == 3 ? "jue" : i == 4 ? "vie" : i == 5 ? "sáb" : "dom"

pct(int ok, int ko) =>
    int tot = ok + ko
    tot == 0 ? "—" : str.tostring(ok) + " ✓ / " + str.tostring(ko) + " ✗  (" + str.tostring(math.round(100.0 * ok / tot)) + "%)"

// ───────────────────────── Motor CRT ─────────────────────────
// ev = dirección del CRT que se confirma en esta vela (0 si no hay)
crtTF(string tf) =>
    [h1, l1, h2, l2, c2, t2] = request.security(syminfo.tickerid, tf, [high[2], low[2], high[1], low[1], close[1], time[1]], lookahead = barmerge.lookahead_on)
    bool ok    = timeframe.in_seconds() < timeframe.in_seconds(tf)
    bool nueva = not na(t2) and t2 != t2[1]
    int  crt   = na(h1) or na(h2) ? 0 : l2 < l1 and h2 <= h1 and c2 > l1 and c2 < h1 ? 1 : h2 > h1 and l2 >= l1 and c2 < h1 and c2 > l1 ? -1 : 0
    int  ev    = ok and nueva ? crt : 0
    float tgt  = crt == 1 ? h1 : l1
    float inv  = crt == 1 ? l2 : h2
    // inicio (bar_index) de la vela 1 para dibujar el rango CRH · CRL
    var int b0 = na
    var int b1 = na
    var int b2 = na
    if nueva
        b2 := b1
        b1 := b0
        b0 := bar_index
    [ok, ev, nueva, tgt, inv, t2, c2, h1, l1, na(b2) ? bar_index : b2]

[okW, evW, nuevaW, tgW, inW, t2W, ciW, hiW, loW, biW] = crtTF("W")
[okD, evD, nuevaD, tgD, inD, t2D, ciD, hiD, loD, biD] = crtTF("D")
[ok4, ev4r, nueva4, tg4, in4, t24, ci4, hi4, lo4, bi4] = crtTF("240")

// ───────────────────────── Semanal (confluencia ★) ─────────────────────────
var int   wDir = 0
var float wTgt = na
var float wInv = na
var int   wSt  = 0
if nuevaW and okW
    if evW != 0
        wDir := evW
        wTgt := tgW
        wInv := inW
        wSt  := 1
    else if wSt == 1 and SOLO3
        wSt := 4
// Línea del objetivo semanal
var line  wLin = na
var label wLb  = na
if nuevaW and okW and evW != 0 and verObjW
    if not na(wLin)
        line.delete(wLin)
    if not na(wLb)
        label.delete(wLb)
    int xw = math.max(math.min(biW, bar_index), bar_index - 4999)
    wLin := line.new(xw, tgW, bar_index + 3, tgW, color = evW == 1 ? cUp : cDn, style = line.style_dashed, width = 2)
    wLb  := label.new(bar_index + 3, tgW, "Obj W " + (evW == 1 ? "▲ " : "▼ ") + str.tostring(tgW, format.mintick), style = label.style_label_left, color = color.new(color.black, 100), textcolor = evW == 1 ? cUp : cDn, size = size.tiny)
if wSt == 1
    if not na(wLin)
        line.set_x2(wLin, bar_index + 3)
    if not na(wLb)
        label.set_x(wLb, bar_index + 3)
    if wDir == 1 ? high >= wTgt : low <= wTgt
        wSt := 2
        if not na(wLb)
            label.set_text(wLb, "Obj W ✓")
    else if wDir == 1 ? close < wInv : close > wInv
        wSt := 3
        if not na(wLin)
            line.set_color(wLin, color.new(chart.fg_color, 70))
        if not na(wLb)
            label.set_text(wLb, "Obj W ✗")

// ───────────────────────── Seguimiento de cada CRT (estadística) ─────────────────────────
type Set
    int    dir
    float  tgt
    float  inv
    int    tipo     // 0 diario · 1 4H válido · 2 4H no alineado · 3 4H rechazado por calidad
    bool   star     // 4H alineado y además el semanal a favor
    bool   clave    // 4H en vela clave 1/5/9 NY
    int    dia      // día de la semana (diario)
    label  lb
    string txt

var array<Set> sets = array.new<Set>()
var array<label> marcas = array.new<label>()

var int dOk = 0
var int dKo = 0
var int aOk = 0
var int aKo = 0
var int sOk = 0
var int sKo = 0
var int kOk = 0
var int kKo = 0
var int nOk = 0
var int nKo = 0
var int xOk = 0     // rechazados por calidad (para comparar)
var int xKo = 0
var int setCens = 0 // CRT estructurales descartados del seguimiento sin resolver (límite de memoria)
var array<int> diaOk  = array.new<int>(7, 0)
var array<int> diaTot = array.new<int>(7, 0)
var float rrSum = 0.0
var int   rrN   = 0


// ───────────────────────── Operaciones (backtest honesto, cada una con su estado) ─────────────────────────
type Op
    int   dir
    int   modo      // 0 entrada al cierre de la vela 2 · 1 entrada límite
    float ent
    float sl
    float tp2
    float tp3       // na si no hay objetivo diario más allá del TP2
    int   fase      // 0 esperando fill · 1 abierta · 2 TP2 tomado, resto con stop en BE
    int   vence     // solo límite: hasta cuándo vale la orden (ms)
    float r2        // R del TP2 desde la entrada real

type Est
    int   n   = 0   // operaciones ejecutadas y cerradas
    int   nNo = 0   // órdenes límite no ejecutadas
    int   nAmb = 0  // límite: fill y TP2 en la misma vela (orden desconocido) → fuera de resultados
    int   nCens = 0 // descartadas sin resolver por el límite de memoria
    int   nW  = 0
    int   nL  = 0
    int   nBE = 0
    float sR  = 0.0
    float gW  = 0.0
    float gL  = 0.0
    float eq  = 0.0
    float pk  = 0.0
    float dd  = 0.0

method cerrar(Est e, float r) =>
    e.n  := e.n + 1
    e.sR := e.sR + r
    if r > 0.0001
        e.nW := e.nW + 1
        e.gW := e.gW + r
    else if r < -0.0001
        e.nL := e.nL + 1
        e.gL := e.gL - r
    else
        e.nBE := e.nBE + 1
    e.eq := e.eq + r
    e.pk := math.max(e.pk, e.eq)
    e.dd := math.max(e.dd, e.pk - e.eq)

var array<Op> ops = array.new<Op>()
var Est est0 = Est.new()
var Est est1 = Est.new()
var int ambEst = 0      // CRT estructurales con objetivo e invalidación en la misma vela (contados como ✗)
var int nDet  = 0       // CRT de 4H detectados (tras el filtro de velas clave)
var int nAliT = 0       // alineados con el diario
var int nRech = 0       // rechazados por calidad
var int nValT = 0       // válidos (operables)

costoP(float px) =>
    syminfo.type == "crypto" ? px * costoPct / 100 : costoFijo

// ───────────────────────── Rango CRH · CRL (líneas como en la foto) ─────────────────────────
type Rango
    line  hi
    line  lo
    line  mid
    label lh
    label ll

estiloR() =>
    estR == "Rayas" ? line.style_dashed : estR == "Sólida" ? line.style_solid : line.style_dotted

nuevoRango(int bIni, float h, float l, int dir, string tf, color c) =>
    int x1 = math.max(math.min(bIni, bar_index), bar_index - 4999)
    line  lH = line.new(x1, h, bar_index + 3, h, color = color.new(c, dir == 1 ? 0 : 35), style = estiloR(), width = dir == 1 ? 2 : 1)
    line  lL = line.new(x1, l, bar_index + 3, l, color = color.new(c, dir == -1 ? 0 : 35), style = estiloR(), width = dir == -1 ? 2 : 1)
    line  lM = ver50 ? line.new(x1, (h + l) / 2, bar_index + 3, (h + l) / 2, color = color.new(chart.fg_color, 60), style = line.style_dotted, width = 1) : na
    label tH = txtR ? label.new(bar_index + 3, h, "CRH " + tf + (dir == 1 ? " · Obj" : ""), style = label.style_label_left, color = color.new(c, 100), textcolor = c, size = size.tiny) : na
    label tL = txtR ? label.new(bar_index + 3, l, "CRL " + tf + (dir == -1 ? " · Obj" : ""), style = label.style_label_left, color = color.new(c, 100), textcolor = c, size = size.tiny) : na
    Rango.new(lH, lL, lM, tH, tL)

method mover(Rango r) =>
    if not na(r)
        int x = bar_index + 3
        if not na(r.hi)
            line.set_x2(r.hi, x)
        if not na(r.lo)
            line.set_x2(r.lo, x)
        if not na(r.mid)
            line.set_x2(r.mid, x)
        if not na(r.lh)
            label.set_x(r.lh, x)
        if not na(r.ll)
            label.set_x(r.ll, x)

method borrar(Rango r) =>
    if not na(r)
        if not na(r.hi)
            line.delete(r.hi)
        if not na(r.lo)
            line.delete(r.lo)
        if not na(r.mid)
            line.delete(r.mid)
        if not na(r.lh)
            label.delete(r.lh)
        if not na(r.ll)
            label.delete(r.ll)

var Rango rgD = na
var Rango rg4 = na

// ───────────────────────── Niveles de trade (como en la foto: Liquidez · CRT H/L · Entrada · TP1 · TP2) ─────────────────────────
type Trade
    array<line>  ls
    array<label> lbs
    box          bR
    box          bG

etqT(float y, string tx, color c) =>
    label.new(bar_index + 3, y, tx, style = label.style_label_left, color = c, textcolor = color.white, size = size.tiny)

nuevoTrade(int bIni, float h1, float l1, float liq, float e2, int dir, float tp3In) =>
    int   x1  = math.max(math.min(bIni, bar_index), bar_index - 4999)
    int   xe  = bar_index
    int   x2  = bar_index + 3
    float tp2 = dir == 1 ? h1 : l1
    float e1  = dir == 1 ? l1 : h1
    float mid = (h1 + l1) / 2
    float tp1 = mid                                   // 50% exacto del rango de la vela 1
    bool  sup = dir == 1 ? e2 >= mid : e2 <= mid       // la entrada ya está más allá del 50%
    float rsk = math.abs(e2 - liq)
    string r1 = sup ? " · ya superado" : rsk > 0 ? " · 1:" + str.tostring(math.abs(tp1 - e2) / rsk, "#.#") : ""
    string r2 = rsk > 0 ? " · 1:" + str.tostring(math.abs(tp2 - e2) / rsk, "#.#") : ""
    array<line>  ls  = array.new<line>()
    array<label> lbs = array.new<label>()
    ls.push(line.new(x1, h1, x2, h1, color = color.new(chart.fg_color, 30), style = line.style_dotted))
    ls.push(line.new(x1, l1, x2, l1, color = color.new(chart.fg_color, 30), style = line.style_dotted))
    ls.push(line.new(xe, liq, x2, liq, color = cLiq, width = 1))
    ls.push(line.new(xe, e2, x2, e2, color = cEnt, style = line.style_dashed))
    ls.push(line.new(xe, tp1, x2, tp1, color = cTP, style = line.style_dotted))
    string nH = "CRT H " + f(h1) + (dir == -1 ? (trE1 ? " · Entrada 1" : "") : " · TP2" + r2)
    string nL = "CRT L " + f(l1) + (dir == 1 ? (trE1 ? " · Entrada 1" : "") : " · TP2" + r2)
    lbs.push(etqT(liq, "Liquidez · SL " + f(liq), cLiq))
    lbs.push(etqT(h1, nH, dir == -1 ? cEnt : cTP))
    lbs.push(etqT(l1, nL, dir == 1 ? cEnt : cTP))
    lbs.push(etqT(e2, "Entrada 2 " + f(e2), cEnt))
    lbs.push(etqT(tp1, "TP1 50% " + f(tp1) + r1, cTP))
    // TP3 = objetivo del CRT diario (solo si está más allá del TP2)
    bool  hay3 = not na(tp3In) and (dir == 1 ? tp3In > tp2 : tp3In < tp2)
    if hay3
        ls.push(line.new(xe, tp3In, x2, tp3In, color = cTP, style = line.style_dashed, width = 2))
        lbs.push(etqT(tp3In, "TP3 · Obj D " + f(tp3In) + (rsk > 0 ? " · 1:" + str.tostring(math.abs(tp3In - e2) / rsk, "#.#") : "") + " · tras TP2: stop a entrada", cTP))
    // Entrada límite: retroceso hacia la mecha, mismo stop
    if not na(pctLim)
        float eL = e2 + (liq - e2) * pctLim / 100
        float rL = math.abs(eL - liq)
        string rr2 = rL > 0 ? " · TP2 1:" + str.tostring(math.abs(tp2 - eL) / rL, "#.#") : ""
        string rr3 = rL > 0 and hay3 ? " · TP3 1:" + str.tostring(math.abs(tp3In - eL) / rL, "#.#") : ""
        ls.push(line.new(xe, eL, x2, eL, color = cEnt, style = line.style_dotted, width = 2))
        lbs.push(etqT(eL, "Entrada límite " + str.tostring(pctLim, "#") + "% " + f(eL) + rr2 + rr3, color.new(cEnt, 25)))
    box bR = trZon ? box.new(xe, math.max(e2, liq), x2, math.min(e2, liq), border_color = na, bgcolor = color.new(cDn, 82)) : na
    box bG = trZon ? box.new(xe, math.max(e2, tp2), x2, math.min(e2, tp2), border_color = na, bgcolor = color.new(cEnt, 85)) : na
    Trade.new(ls, lbs, bR, bG)

method mover(Trade t) =>
    if not na(t)
        int x = bar_index + 3
        for l in t.ls
            if not na(l)
                line.set_x2(l, x)
        for lb in t.lbs
            if not na(lb)
                label.set_x(lb, x)
        if not na(t.bR)
            box.set_right(t.bR, x)
        if not na(t.bG)
            box.set_right(t.bG, x)

method borrar(Trade t) =>
    if not na(t)
        for l in t.ls
            if not na(l)
                line.delete(l)
        for lb in t.lbs
            if not na(lb)
                label.delete(lb)
        if not na(t.bR)
            box.delete(t.bR)
        if not na(t.bG)
            box.delete(t.bG)

var Trade tr4 = na
// Estado del trade DIBUJADO (solo se dibuja el último; las estadísticas siguen todas las
// operaciones por separado en 'ops'): 0 sin trade · 1 activo · 2 TP2 tocado (stop en BE)
var int   tFase = 0
var int   tDir  = 0
var float tEnt  = na
var float tSL   = na
var float tTP2  = na
var float tTP3  = na

// Etiquetas: "Todas" (hasta nMax) · "Solo la última" (la del último CRT D y la del último 4H) · "Ninguna"
var array<label> ult = array.new<label>(2)   // [0] último CRT D · [1] último 4H
guardarMarca(label lb, bool esD) =>
    if not na(lb)
        if etq == "Ninguna"
            label.delete(lb)
        else if etq == "Solo la última"
            int k = esD ? 0 : 1
            label old = ult.get(k)
            if not na(old)
                label.delete(old)
            ult.set(k, lb)
        else
            marcas.push(lb)
            if marcas.size() > nMax
                label.delete(marcas.shift())

// ───────────────────────── CRT diario: el plan de la semana ─────────────────────────
var int    dDir = 0
var float  dTgt = na
var float  dInv = na
var int    dSt  = 0
var string dDia = ""
var line   dLin = na

if nuevaD and okD
    if evD != 0
        if not na(dLin)
            line.set_extend(dLin, extend.none)
            line.set_x2(dLin, bar_index)
        dDir := evD
        dTgt := tgD
        dInv := inD
        dSt  := 1
        int di = diaIdx(t2D + 8 * 3600000)   // +8 h: la vela diaria abre la tarde anterior en hora de NY
        dDia := diaNom(di)
        color c = colDir(evD)
        string tx = "CRT D " + flecha(evD) + " (" + dDia + ")"
        label lb = label.new(bar_index, evD == 1 ? low : high, tx, style = evD == 1 ? label.style_label_up : label.style_label_down, color = color.new(c, 10), textcolor = color.white, size = sz(tamD), tooltip = "CRT diario: el plan de la semana\nObjetivo: " + f(tgD) + "\nInvalidación: " + f(inD) + (wSt == 1 ? "\nSemanal: " + flecha(wDir) + (wDir == evD ? " a favor ★" : " en contra") : ""))
        guardarMarca(lb, true)
        sets.push(Set.new(evD, tgD, inD, 0, false, false, di, lb, tx))
        if verRD
            rgD.borrar()
            rgD := nuevoRango(biD, hiD, loD, evD, "D", c)
        if verObjD and not verRD
            dLin := line.new(bar_index, tgD, bar_index + 1, tgD, extend = extend.right, color = color.new(c, 20), style = line.style_dashed, width = 2)
        if aD
            alert("CRT Ritmo · " + syminfo.ticker + " · CRT DIARIO " + (evD == 1 ? "ALCISTA ▲" : "BAJISTA ▼") + " · objetivo " + f(tgD) + " · invalidación " + f(inD) + (wSt == 1 and wDir == evD ? " · semanal a favor ★" : ""), alert.freq_once_per_bar)
    else if dSt == 1 and SOLO3
        dSt := 4
        if not na(dLin)
            line.set_extend(dLin, extend.none)
            line.set_x2(dLin, bar_index)

if dSt == 1
    rgD.mover()
    if dDir == 1 ? high >= dTgt : low <= dTgt
        dSt := 2
    else if dDir == 1 ? close < dInv : close > dInv
        dSt := 3
    if dSt != 1
        if not na(dLin)
            line.set_extend(dLin, extend.none)
            line.set_x2(dLin, bar_index)
        if borrarFin
            rgD.borrar()
            rgD := na
            if not na(dLin)
                line.delete(dLin)
            dLin := na

// ───────────────────────── CRT de 4H: el movimiento del día ─────────────────────────
int  hNY   = na(t24) ? -1 : hour(t24, "America/New_York")
bool clave = hNY == 1 or hNY == 5 or hNY == 9
// Si el activo nunca abre velas de 4H a la 1/5/9 NY (BTC y cripto), el filtro se ignora solo
var bool hayClave = false
if nueva4 and clave
    hayClave := true
bool filtroClave = soloClave and hayClave
int  ev4   = ev4r != 0 and (not filtroClave or clave) ? ev4r : 0

var int    hDir  = 0
var float  hTgt  = na
var float  hInv  = na
var int    hSt   = 0
var string hHora = ""
var string hHoraAR = ""
var bool   hAli  = false
var bool   hStar = false
var float  hRR   = na
var string hFil  = ""
var int    nAliD = 0     // CRT de 4H alineados desde el último CRT diario
var int    nValD = 0     // CRT de 4H válidos desde el último CRT diario
if evD != 0 and okD
    nAliD := 0
    nValD := 0

if ev4 != 0
    bool  alineado = dSt == 1 and ev4 == dDir
    // Filtro de calidad
    float rngC  = hi4 - lo4
    float barr  = rngC > 0 ? math.abs(in4 - (ev4 == 1 ? lo4 : hi4)) / rngC : 0.0
    bool  okBar = barr < 1.0 / 3
    bool  usaEd = filCal == "Auto (oro: barrido · BTC: barrido + 1er 4H)" and syminfo.type == "crypto"
    bool  okEd  = primerDef == "Primer alineado del CRT diario" ? nAliD == 0 : nValD == 0
    bool  calidad = filCal == "Apagado" or (okBar and (not usaEd or okEd))
    string motivo = not okBar ? "barrido grande" : "no es el 1er 4H del diario"
    if alineado
        nAliD += 1
    bool  valido   = alineado and calidad
    if valido
        nValD += 1
    nDet  += 1
    nAliT += alineado ? 1 : 0
    nRech += alineado and not calidad ? 1 : 0
    nValT += valido ? 1 : 0
    hFil := alineado and not calidad ? motivo : ""
    bool  estrella = valido and wSt == 1 and wDir == ev4
    float riesgo   = math.abs(ci4 - in4)   // desde el cierre de la vela 2 hasta su mecha
    float rr       = riesgo > 0 ? math.abs(tg4 - ci4) / riesgo : na
    hDir  := ev4
    hTgt  := tg4
    hInv  := in4
    hSt   := 1
    hHora := str.format("{0,number,00}:00 NY", hNY)
    hHoraAR := str.format("{0,number,00}h AR", hour(t24, "America/Argentina/Buenos_Aires"))
    hAli  := valido
    hStar := estrella
    hRR   := rr
    string tx = "4H " + flecha(ev4) + (estrella ? " ★" : "")
    string tip = "CRT de 4H (vela 2 abre " + hHora + (clave ? ", vela clave" : "") + ")" + (alineado ? "\nAlineado con el CRT diario" + (estrella ? " y con el semanal ★" : "") : "\nNo alineado con el diario") + "\nObjetivo: " + f(tg4) + "\nInvalidación: " + f(in4) + (na(rr) ? "" : "\nR:R estimado: 1:" + str.tostring(rr, "#.#"))
    label lb = na
    if valido
        lb := label.new(bar_index, ev4 == 1 ? low : high, tx, style = ev4 == 1 ? label.style_label_up : label.style_label_down, color = color.new(colDir(ev4), 15), textcolor = color.white, size = sz(tam4), tooltip = tip)
        if not na(rr)
            rrSum += rr
            rrN   += 1
    else if alineado
        lb := label.new(bar_index, ev4 == 1 ? low : high, tx + " · filtrado", style = ev4 == 1 ? label.style_label_up : label.style_label_down, color = color.new(chart.fg_color, 80), textcolor = color.new(chart.fg_color, 30), size = sz(tam4), tooltip = tip + "\nFiltrado por calidad: " + motivo)
    else if noAli == "Etiqueta"
        lb := label.new(bar_index, ev4 == 1 ? low : high, tx, style = ev4 == 1 ? label.style_label_up : label.style_label_down, color = color.new(chart.fg_color, 85), textcolor = color.new(chart.fg_color, 40), size = sz(tam4), tooltip = tip)
    else if noAli == "Punto"
        lb := label.new(bar_index, ev4 == 1 ? low : high, "", style = label.style_circle, color = color.new(colDir(ev4), 55), size = size.tiny, tooltip = tip)
    guardarMarca(lb, false)
    bool conTrade = trMod == "Todo CRT de 4H" or (trMod == "4H alineado" and valido)
    if conTrade or (verR4 and (alineado or noAli != "Ocultar"))
        rg4.borrar()
        tr4.borrar()
        rg4 := na
        tr4 := na
    if conTrade
        tr4 := nuevoTrade(bi4, hi4, lo4, in4, ci4, ev4, trTP3 and valido ? dTgt : na)
        tFase := 1
        tDir  := ev4
        tEnt  := ci4
        tSL   := in4
        tTP2  := tg4
        tTP3  := trTP3 and valido and (ev4 == 1 ? dTgt > tg4 : dTgt < tg4) ? dTgt : na
    else if verR4 and (alineado or noAli != "Ocultar")
        rg4 := nuevoRango(bi4, hi4, lo4, ev4, "4H", alineado ? colDir(ev4) : color.new(chart.fg_color, 40))
    sets.push(Set.new(ev4, tg4, in4, valido ? 1 : alineado ? 3 : 2, estrella, clave, 0, lb, (noAli == "Punto" and not alineado) or (alineado and not valido) ? "" : tx))
    // Operaciones para la estadística (solo señales válidas): al cierre y, si está activa, límite
    if valido and riesgo > 0
        float tp3o = trTP3 and (ev4 == 1 ? dTgt > tg4 : dTgt < tg4) ? dTgt : na
        ops.push(Op.new(ev4, 0, ci4, in4, tg4, tp3o, 1, na, math.abs(tg4 - ci4) / riesgo))
        if not na(pctLim)
            float eLo = ci4 + (in4 - ci4) * pctLim / 100
            float rLo = math.abs(eLo - in4)
            if rLo > 0
                ops.push(Op.new(ev4, 1, eLo, in4, tg4, tp3o, 0, time + limHoras * 3600000, math.abs(tg4 - eLo) / rLo))
    if valido and a4
        alert("CRT Ritmo · " + syminfo.ticker + " · CRT 4H " + (ev4 == 1 ? "ALCISTA ▲" : "BAJISTA ▼") + " alineado con el diario" + (estrella ? " y el semanal ★" : "") + (clave ? " · vela clave " + hHora : "") + " · entrada " + f(ci4) + " · SL " + f(in4) + " · TP1 (50%) " + f((hi4 + lo4) / 2) + " · TP2 " + f(tg4) + (trTP3 and valido and (ev4 == 1 ? dTgt > tg4 : dTgt < tg4) ? " · TP3 (obj D) " + f(dTgt) : "") + (na(rr) ? "" : " · R:R 1:" + str.tostring(rr, "#.#")), alert.freq_once_per_bar)

// Seguimiento del trade dibujado (desde la vela siguiente a su creación)
if tFase > 0 and ev4 == 0
    bool tocaSL  = tDir == 1 ? low <= tSL : high >= tSL
    bool tocaTP2 = tDir == 1 ? high >= tTP2 : low <= tTP2
    if tFase == 1
        if tocaSL
            tFase := 0
        else if tocaTP2
            tFase := na(tTP3) ? 0 : 2
    else if tFase == 2
        bool tocaTP3 = tDir == 1 ? high >= tTP3 : low <= tTP3
        bool tocaBE  = tDir == 1 ? low <= tEnt : high >= tEnt
        if tocaTP3 or tocaBE or dSt != 1
            tFase := 0
    if tFase == 0 and borrarFin
        tr4.borrar()
        tr4 := na
// Los niveles se estiran mientras el trade siga vivo
if tFase > 0 or (not borrarFin and (hSt == 1 or (hSt == 2 and hAli and trTP3 and dSt == 1)))
    tr4.mover()
if hSt == 1
    rg4.mover()
    if hDir == 1 ? high >= hTgt : low <= hTgt
        hSt := 2
    else if hDir == 1 ? close < hInv : close > hInv
        hSt := 3
    if hSt != 1 and borrarFin
        rg4.borrar()
        rg4 := na

// ───────────────────────── Velas clave del oro (4H que abren 1 · 5 · 9 NY) ─────────────────────────
int  hBar   = hour(time, "America/New_York")
int  inicioClave = hBar >= 1 and hBar < 5 ? 1 : hBar >= 5 and hBar < 9 ? 5 : hBar >= 9 and hBar < 13 ? 9 : -1
bool enClave = hayClave and inicioClave > 0 and timeframe.in_seconds() <= 3600 and time >= timenow - 36 * 3600000   // solo hoy/ayer, para no ensuciar
bgcolor(sombra and enClave ? color.new(#FFB300, inicioClave == 9 ? 88 : 93) : na, title = "Velas clave")

// ───────────────────────── Sesión de Asia: máximo y mínimo ─────────────────────────
bool enAsia = verAsia and not na(time(timeframe.period, sesAsia, "America/New_York")) and timeframe.in_seconds() <= 3600
var float aH = na
var float aL = na
var line  laH = na
var line  laL = na
var label lbAH = na
var label lbAL = na
var bool  bAH = false
var bool  bAL = false
var bool  aFin = false
if enAsia and not enAsia[1]
    if not na(laH)
        line.delete(laH)
    if not na(laL)
        line.delete(laL)
    if not na(lbAH)
        label.delete(lbAH)
    if not na(lbAL)
        label.delete(lbAL)
    aH := high
    aL := low
    bAH := false
    bAL := false
    aFin := false
    laH := line.new(bar_index, aH, bar_index + 3, aH, color = cAsia, style = line.style_dotted)
    laL := line.new(bar_index, aL, bar_index + 3, aL, color = cAsia, style = line.style_dotted)
    lbAH := label.new(bar_index + 3, aH, "Asia H", style = label.style_label_left, color = color.new(cAsia, 100), textcolor = cAsia, size = size.tiny)
    lbAL := label.new(bar_index + 3, aL, "Asia L", style = label.style_label_left, color = color.new(cAsia, 100), textcolor = cAsia, size = size.tiny)
else if enAsia
    aH := math.max(aH, high)
    aL := math.min(aL, low)
    line.set_y1(laH, aH)
    line.set_y2(laH, aH)
    line.set_y1(laL, aL)
    line.set_y2(laL, aL)
    label.set_y(lbAH, aH)
    label.set_y(lbAL, aL)
else if not na(aH)
    aFin := true
    if not bAH and high > aH
        bAH := true
        label.set_text(lbAH, "Asia H · barrida")
        line.set_color(laH, color.new(cAsia, 60))
    if not bAL and low < aL
        bAL := true
        label.set_text(lbAL, "Asia L · barrida")
        line.set_color(laL, color.new(cAsia, 60))
if not na(aH)
    line.set_x2(laH, bar_index + 3)
    line.set_x2(laL, bar_index + 3)
    label.set_x(lbAH, bar_index + 3)
    label.set_x(lbAL, bar_index + 3)

// ───────────────────────── Resolver CRT (estructura: ¿llegó al objetivo antes de cerrar más allá de la mecha?) ─────────────────────────
// Solo con la vela cerrada (igual que la simulación). Objetivo e invalidación en la misma vela → ✗.
if barstate.isconfirmed and sets.size() > 0
    for i = sets.size() - 1 to 0
        Set s = sets.get(i)
        bool tgHit = s.dir == 1 ? high >= s.tgt : low <= s.tgt
        bool iv = s.dir == 1 ? close < s.inv : close > s.inv
        bool tg = tgHit and not iv
        if tgHit and iv
            ambEst += 1
        if tgHit or iv
            if s.tipo == 0
                dOk += tg ? 1 : 0
                dKo += tg ? 0 : 1
                diaTot.set(s.dia, diaTot.get(s.dia) + 1)
                if tg
                    diaOk.set(s.dia, diaOk.get(s.dia) + 1)
            else if s.tipo == 1
                aOk += tg ? 1 : 0
                aKo += tg ? 0 : 1
                if s.star
                    sOk += tg ? 1 : 0
                    sKo += tg ? 0 : 1
                if s.clave
                    kOk += tg ? 1 : 0
                    kKo += tg ? 0 : 1
            else if s.tipo == 2
                nOk += tg ? 1 : 0
                nKo += tg ? 0 : 1
            else
                xOk += tg ? 1 : 0
                xKo += tg ? 0 : 1
            if not na(s.lb)
                if borrarFin and etq != "Todas"
                    label.delete(s.lb)
                else if s.txt != ""
                    label.set_text(s.lb, s.txt + (tg ? " ✓" : " ✗"))
                    if not tg
                        label.set_color(s.lb, color.new(chart.fg_color, 75))
            if aRes and s.tipo <= 1 and barstate.isconfirmed
                alert("CRT Ritmo · " + syminfo.ticker + " · " + s.txt + (tg ? " → objetivo ✓ " + f(s.tgt) : tgHit ? " → objetivo e invalidación en la misma vela: cuenta como ✗" : " → invalidado ✗ " + f(s.inv)), alert.freq_once_per_bar_close)
            sets.remove(i)
// límite de memoria: si se supera, se informa en el panel (no se borra en silencio)
while sets.size() > 500
    sets.shift()
    setCens += 1

// ───────────────────────── Simulación de operaciones (solo velas cerradas) ─────────────────────────
// Escenarios: stop antes de TP2 → −1R · TP2 y vuelve a la entrada → ½·R2 · TP2 y TP3 → ½·R2 + ½·R3
// Sin TP3 → todo en TP2 (R2). Misma vela de H1 con stop y objetivo → stop. Costos descontados en R.
// Reglas intrabar: ver encabezado (fill+TP2 → ambigua · TP2+entrada → BE · TP2+TP3 sin entrada → TP3).
if barstate.isconfirmed and ops.size() > 0
    for i = ops.size() - 1 to 0
        Op o = ops.get(i)
        float res = na
        bool  noEj = false
        bool  slHit  = o.dir == 1 ? low <= o.sl : high >= o.sl
        bool  tp2Hit = o.dir == 1 ? high >= o.tp2 : low <= o.tp2
        bool  amb = false
        bool  beHit = o.dir == 1 ? low <= o.ent : high >= o.ent
        bool  t3Hit = not na(o.tp3) and (o.dir == 1 ? high >= o.tp3 : low <= o.tp3)
        float r3    = na(o.tp3) ? na : math.abs(o.tp3 - o.ent) / math.abs(o.ent - o.sl)
        if o.fase == 0
            bool fill = o.dir == 1 ? low <= o.ent : high >= o.ent
            if fill
                if slHit
                    res := -1.0             // fill y stop en la misma vela → pérdida
                else if tp2Hit
                    amb := true             // fill y TP2 en la misma vela: orden desconocido → no se cuenta
                else
                    o.fase := 1
            else if tp2Hit or time >= o.vence
                noEj := true
        else if o.fase == 1
            if slHit
                res := -1.0                 // stop y TP2 en la misma vela → stop
            else if tp2Hit
                if na(o.tp3)
                    res := o.r2
                else if beHit
                    res := 0.5 * o.r2       // TP2 y vuelta a la entrada en la misma vela → BE
                else if t3Hit
                    res := 0.5 * o.r2 + 0.5 * r3   // TP3 en la misma vela, sin tocar la entrada
                else
                    o.fase := 2
        else if o.fase == 2
            if beHit
                res := 0.5 * o.r2           // BE y TP3 en la misma vela → BE
            else if t3Hit
                res := 0.5 * o.r2 + 0.5 * r3
        if noEj or amb
            if o.modo == 0
                est0.nNo := est0.nNo + (noEj ? 1 : 0)
                est0.nAmb := est0.nAmb + (amb ? 1 : 0)
            else
                est1.nNo := est1.nNo + (noEj ? 1 : 0)
                est1.nAmb := est1.nAmb + (amb ? 1 : 0)
            ops.remove(i)
        else if not na(res)
            float rNeto = res - costoP(o.ent) / math.abs(o.ent - o.sl)
            if o.modo == 0
                est0.cerrar(rNeto)
            else
                est1.cerrar(rNeto)
            ops.remove(i)
while ops.size() > 300
    Op viejo = ops.shift()
    if viejo.modo == 0
        est0.nCens := est0.nCens + 1
    else
        est1.nCens := est1.nCens + 1

// ───────────────────────── Frecuencia: ¿se cumple la frase? ─────────────────────────
int  tW = time("W")
int  tD = time("D")
var int semanas  = 0
var int semConD  = 0
var int crtSem   = 0
var int dias     = 0
var int diasCon4 = 0
var int diasAli  = 0
var int crt4Hoy  = 0
var bool aliHoy  = false
var bool primeraSem = true
var bool primerDia  = true

if not na(tW) and tW != tW[1]
    if not primeraSem
        semanas += 1
        semConD += crtSem > 0 ? 1 : 0
    primeraSem := false
    crtSem := 0
if not na(tD) and tD != tD[1]
    if not primerDia
        dias += 1
        diasCon4 += crt4Hoy > 0 ? 1 : 0
        diasAli  += aliHoy ? 1 : 0
    primerDia := false
    crt4Hoy := 0
    aliHoy  := false
if evD != 0
    crtSem += 1
if ev4 != 0
    crt4Hoy += 1
    aliHoy := aliHoy or (dSt == 1 and ev4 == dDir)

// ───────────────────────── Panel ─────────────────────────
pos() =>
    switch posP
        "Abajo derecha"    => position.bottom_right
        "Abajo izquierda"  => position.bottom_left
        "Arriba izquierda" => position.top_left
        => position.top_right

var table tb = table.new(pos(), 2, 22, bgcolor = color.new(chart.bg_color, 10), border_color = color.new(chart.fg_color, 85), border_width = 1, frame_color = color.new(chart.fg_color, 70), frame_width = 1)

celda(int r, string k, string v, color cv, string ts) =>
    table.cell(tb, 0, r, k, text_color = color.new(chart.fg_color, 40), text_size = ts, text_halign = text.align_left)
    table.cell(tb, 1, r, v, text_color = cv, text_size = ts, text_halign = text.align_left)
    r + 1

txtEst(Est e, bool lim, int abiertas) =>
    string a = (lim ? str.tostring(e.n) + " ejec. · " + str.tostring(e.nNo) + " no ejec. · " + str.tostring(e.nAmb) + " ambiguas" : str.tostring(e.n) + " ops") + (abiertas > 0 ? " · " + str.tostring(abiertas) + " abiertas" : "") + (e.nCens > 0 ? " · ⚠ " + str.tostring(e.nCens) + " censuradas: muestra incompleta" : "")
    e.n == 0 ? a : a + " · " + str.tostring(e.nW) + "G/" + str.tostring(e.nL) + "P/" + str.tostring(e.nBE) + "BE · gana " + str.tostring(math.round(100.0 * e.nW / e.n)) + "% · Ø " + (e.sR >= 0 ? "+" : "") + str.tostring(e.sR / e.n, "#.##") + "R · acum " + str.tostring(e.sR, "#.#") + "R · PF " + (e.gL > 0 ? str.tostring(e.gW / e.gL, "#.##") : "∞") + " · DD " + str.tostring(e.dd, "#.#") + "R"

estado(int st) =>
    st == 1 ? "Activo" : st == 2 ? "Objetivo ✓" : st == 3 ? "Invalidado ✗" : st == 4 ? "Venció" : ""

if pModo != "Oculto" and barstate.islast
    string ts  = tamP == "Muy chico" ? size.tiny : tamP == "Chico" ? size.small : size.normal
    color  fg  = chart.fg_color
    color  dm  = color.new(fg, 55)
    bool   full = pModo == "Completo"
    bool   cel  = pModo == "Celular"
    int    r   = 0

    // Panel "Celular": 3 filas cortas para que no se salga de la pantalla
    if cel
        string cD = not okD ? "Bajá a H1" : dDir == 0 or dSt != 1 ? "Sin CRT activo" : flecha(dDir) + " Obj " + f(dTgt)
        string c4 = not ok4 ? "Bajá a H1" : crt4Hoy == 0 or hSt != 1 ? "Sin CRT hoy" : flecha(hDir) + (hStar ? "★" : "") + (hAli ? " alineado" : hFil != "" ? " filtrado (" + hFil + ")" : " no alin.")
        bool   ya = dSt == 1 and crt4Hoy > 0 and hAli and hSt == 1
        string cP = dSt != 1 ? "Esperá el CRT D" : ya ? "✓ Buscá entrada " + flecha(dDir) + (hStar ? " ★" : "") : "Esperá 4H " + flecha(dDir)
        // datos esenciales, en filas cortas
        string cW = not okW ? "—" : wSt == 1 ? flecha(wDir) + " Obj " + f(wTgt) : "Sin CRT"
        cD += dSt == 1 ? " · Inv " + f(dInv) + " (" + dDia + ")" : ""
        c4 += crt4Hoy > 0 and hSt == 1 ? (na(hRR) ? "" : " · 1:" + str.tostring(hRR, "#.#")) + " · vela " + hHoraAR : ""
        Est    eP = na(pctLim) ? est0 : est1
        string cA = eP.n == 0 ? "—" : "Ø " + (eP.sR >= 0 ? "+" : "") + str.tostring(eP.sR / eP.n, "#.##") + "R neto · " + str.tostring(eP.n) + " ops · " + (na(pctLim) ? "cierre" : "límite") + (eP.nCens > 0 ? " · ⚠ incompleta" : "")
        r := celda(r, "W", cW, wSt == 1 ? colDir(wDir) : dm, ts)
        r := celda(r, "D", cD, dSt == 1 ? colDir(dDir) : dm, ts)
        r := celda(r, "4H", c4, crt4Hoy > 0 and hSt == 1 and hAli ? colDir(hDir) : dm, ts)
        r := celda(r, "Plan", cP, ya ? colDir(dDir) : fg, ts)
        if hayClave
            int  hN  = hour(timenow, "America/New_York")
            int  ini = hN >= 1 and hN < 5 ? 1 : hN >= 5 and hN < 9 ? 5 : hN >= 9 and hN < 13 ? 9 : -1
            int  dN  = dayofmonth(timenow, "America/New_York")
            int  mN  = month(timenow, "America/New_York")
            int  yN  = year(timenow, "America/New_York")
            int  prox = hN < 1 ? 1 : hN < 5 ? 5 : hN < 9 ? 9 : 25
            int  tProx = prox == 25 ? timestamp("America/New_York", yN, mN, dN, 1, 0) + 86400000 : timestamp("America/New_York", yN, mN, dN, prox, 0)
            int  tIni  = ini > 0 ? timestamp("America/New_York", yN, mN, dN, ini, 0) : na
            string cK = ini > 0 ? "▶ En vela clave " + str.format("{0,number,00}", hour(tIni, "America/Argentina/Buenos_Aires")) + "h AR · confirma " + str.format("{0,number,00}", hour(tIni + 4 * 3600000, "America/Argentina/Buenos_Aires")) + "h" : "Próxima vela clave " + str.format("{0,number,00}", hour(tProx, "America/Argentina/Buenos_Aires")) + "h AR"
            r := celda(r, "Clave", cK, ini == 9 ? color.new(#FFB300, 0) : fg, ts)
        if verAsia and not na(aH)
            string cAs = "H " + f(aH) + (bAH ? " ✓" : "") + " · L " + f(aL) + (bAL ? " ✓" : "") + (aFin ? "" : " (en curso)")
            r := celda(r, "Asia", cAs, cAsia, ts)
        r := celda(r, "Real", cA, dm, ts)

    if full
        string wTxt = not okW ? "—" : wSt == 1 ? flecha(wDir) + " CRT activo · Obj " + f(wTgt) : "Sin CRT semanal activo"
        r := celda(r, "Semanal", wTxt, wSt == 1 ? colDir(wDir) : dm, ts)

    if not cel
        string sTxt = not okD ? "Bajá el gráfico a H4 o menos" : dDir == 0 ? "Todavía sin CRT diario" : "CRT D " + flecha(dDir) + " (" + dDia + ") · Obj " + f(dTgt) + " · " + estado(dSt) + (crtSem == 0 and dSt == 1 ? " (de la semana pasada)" : "")
        r := celda(r, "Semana", sTxt, dDir != 0 and dSt == 1 ? colDir(dDir) : dm, ts)

        string hTxt = not ok4 ? "Bajá el gráfico a H1 o menos" : crt4Hoy == 0 ? "Todavía sin CRT de 4H hoy" : "CRT 4H " + flecha(hDir) + (hStar ? " ★" : "") + " (" + hHora + ") · " + (hAli ? "alineado" : "no alineado") + " · Obj " + f(hTgt) + (na(hRR) ? "" : " · R:R 1:" + str.tostring(hRR, "#.#")) + " · " + estado(hSt)
        r := celda(r, "Hoy", hTxt, crt4Hoy > 0 and hSt == 1 ? (hAli ? colDir(hDir) : fg) : dm, ts)

        bool   semFav = wSt == 1 and wDir == dDir
        bool   semCon = wSt == 1 and wDir == -dDir
        string plan = dSt != 1 ? "Sin CRT diario activo → esperá el de la semana" : crt4Hoy > 0 and hAli and hSt == 1 ? "✓ Diario " + flecha(dDir) + " + 4H " + flecha(hDir) + (hStar ? " + Semanal ★" : "") + " → buscá tu entrada a favor" : "Diario " + flecha(dDir) + " activo → esperá un CRT de 4H " + flecha(dDir) + (semFav ? " (semanal a favor ★)" : semCon ? " (ojo: semanal en contra)" : "")
        r := celda(r, "Plan", plan, dSt == 1 and crt4Hoy > 0 and hAli and hSt == 1 ? colDir(dDir) : fg, ts)

        if full
            string fr = (semanas == 0 ? "—" : "Semanas con CRT D " + str.tostring(math.round(100.0 * semConD / semanas)) + "% (" + str.tostring(semConD) + "/" + str.tostring(semanas) + ")") + (dias == 0 ? "" : " · Días con CRT 4H " + str.tostring(math.round(100.0 * diasCon4 / dias)) + "% · alineados " + str.tostring(diasAli))
            r := celda(r, "Frecuencia", fr, fg, ts)
            r := celda(r, "Estructura CRT D", pct(dOk, dKo), fg, ts)

        string aliTxt = pct(aOk, aKo) + (rrN == 0 ? "" : " · RR teórico medio 1:" + str.tostring(rrSum / rrN, "#.#"))
        r := celda(r, filtroClave ? "Estructura 4H válido (clave)" : "Estructura 4H válido", aliTxt, aOk + aKo == 0 ? dm : fg, ts)

    if full
        r := celda(r, "  con semanal ★", pct(sOk, sKo), sOk + sKo == 0 ? dm : fg, ts)
        r := celda(r, "  en vela clave", pct(kOk, kKo), kOk + kKo == 0 ? dm : fg, ts)
        r := celda(r, "4H rechazado (calidad)", pct(xOk, xKo), dm, ts)
        r := celda(r, "4H no alineado", pct(nOk, nKo), dm, ts)
        r := celda(r, "Señales 4H", str.tostring(nDet) + " detect. · " + str.tostring(nAliT) + " alin. · " + str.tostring(nRech) + " rechaz. · " + str.tostring(nValT) + " válidas", fg, ts)
        int ab0 = 0
        int ab1 = 0
        for o in ops
            if o.modo == 0
                ab0 += 1
            else if o.fase > 0
                ab1 += 1
        r := celda(r, "Ops · cierre vela 2", txtEst(est0, false, ab0), est0.n == 0 ? dm : fg, ts)
        if not na(pctLim)
            r := celda(r, "Ops · límite " + str.tostring(pctLim, "#") + "%", txtEst(est1, true, ab1), est1.n == 0 ? dm : fg, ts)
        r := celda(r, "Muestra", "CRT sin resolver " + str.tostring(sets.size()) + " · ambiguos (✗) " + str.tostring(ambEst) + (setCens > 0 ? " · ⚠ " + str.tostring(setCens) + " CRT censurados" : "") + " · costos incluidos · el gráfico dibuja solo el último trade", dm, ts)
        // Mejor día para el CRT diario (mínimo 3 casos)
        float mejor = -1.0
        int   mi    = -1
        for i = 0 to 6
            int tot = diaTot.get(i)
            if tot >= 3
                float tasa = 1.0 * diaOk.get(i) / tot
                if tasa > mejor
                    mejor := tasa
                    mi    := i
        string md = mi < 0 ? "— (faltan datos)" : diaNom(mi) + " · " + str.tostring(math.round(100 * mejor)) + "% (" + str.tostring(diaTot.get(mi)) + " CRT)"
        r := celda(r, "Mejor día CRT D", md, mi < 0 ? dm : fg, ts)
        r := celda(r, "Regla", "Un CRT diario cada semana. Un CRT de 4H cada día.", color.new(fg, 35), ts)
```
