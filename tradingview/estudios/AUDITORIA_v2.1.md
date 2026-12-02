# Auditoría estadística final · CRT Ritmo v2.1

Ni el código ni las reglas cambiaron. Script: `auditoria.py` · salida completa: `resultado_auditoria.txt` · operaciones: `auditoria_ops.json`.

## 0. Fuentes y alcance
| Bloque | Fuente | Qué es |
|---|---|---|
| **A. Histórico** | Dukascopy BID, velas de 1H. Oro: 01/2016–11/2026. BTC: 01/2019–11/2026 | Réplica en Python de las reglas de v2.1: filtros, entradas, gestión 50/50, reglas intrabar y costos por defecto (oro 0,40 USD; BTC 0,10%). Cada operación queda registrada. |
| **B. Reciente** | Panel de TradingView, OANDA XAUUSD H1, ~47 semanas | Solo hay totales del panel, no la lista de operaciones. |
| **C. Inferencia** | Calculada sobre A, y sobre B cuando alcanza | Errores estándar, IC, bootstrap y probabilidades. |

Limitación general: Dukascopy y OANDA no tienen los mismos precios. La réplica del período de TradingView en Dukascopy da 23 operaciones de oro (entrada al cierre); TradingView, 18.

---
## 1. Incertidumbre estadística (A + C)
Expectancy neto por operación, en R. IC95 con t de Student y error estándar agrupado por CRT diario:

| Activo · entrada | Período | n | Ø bruto | **Ø neto** | DE | EE | IC95 (t) | IC95 agrupado |
|---|---|---|---|---|---|---|---|---|
| Oro · cierre | 2016–2026 | 223 | +0,101 | **−0,050** | 1,88 | 0,126 | [−0,30; +0,20] | [−0,29; +0,19] |
| Oro · cierre | 2016–2022 | 157 | +0,166 | −0,021 | 1,94 | 0,155 | [−0,33; +0,28] | |
| Oro · cierre | 2023–2026 | 66 | −0,052 | −0,119 | 1,73 | 0,213 | [−0,54; +0,30] | |
| Oro · límite 25% | 2016–2026 | 176 | +0,185 | **−0,030** | 2,52 | 0,190 | [−0,40; +0,34] | [−0,40; +0,34] |
| Oro · límite 25% | 2023–2026 | 50 | −0,065 | −0,159 | 2,53 | 0,358 | [−0,88; +0,56] | |
| BTC · cierre | 2019–2026 | 326 | +0,147 | **−0,094** | 1,85 | 0,102 | [−0,29; +0,11] | igual (1 op por CRT D) |
| BTC · cierre | 2023–2026 | 162 | +0,158 | −0,105 | 1,86 | 0,146 | [−0,39; +0,18] | |
| BTC · límite 50% | 2019–2026 | 210 | +0,499 | **−0,024** | 3,57 | 0,246 | [−0,51; +0,46] | |
| BTC · límite 50% | 2023–2026 | 106 | +0,245 | −0,316 | 3,00 | 0,291 | [−0,89; +0,25] | |

**TradingView (B), sin lista de operaciones.** Se puede acotar la desviación estándar a partir del panel (G/P, Ø y PF). Es un **mínimo**, porque supone que todas las ganadoras rinden lo mismo:
- **Cierre:** n=18, 9G/9P, Ø +0,26R, PF 1,5. De ahí salen ganadora media +1,57R y perdedora media −1,04R.
  - DE ≥ 1,34; EE ≥ 0,32; IC95 ≥ **[−0,41; +0,93]**.
- **Límite 25%:** n=14, 5G/9P, Ø +0,45R, PF 1,67. Ganadora media +3,19R, perdedora media −1,06R.
  - DE ≥ 2,11; EE ≥ 0,56; IC95 ≥ **[−0,77; +1,67]**.
- Con la DE histórica (1,9–2,5), los intervalos son aún más anchos: ±1,0R y ±1,3R.
- **El "±0,5R" que dije antes estaba subestimado.**
- La réplica de ese período en Dukascopy da oro al cierre Ø +0,57 (IC95 [−0,53; +1,68]) y límite +1,01 (IC95 [−0,81; +2,82]). **Ninguno excluye el cero.**

**Tamaño de muestra necesario** (DE ≈ 1,9; IC95 que excluya el cero):
| Para demostrar una ventaja de... | Operaciones necesarias | Años de oro (~21 ops/año) |
|---|---|---|
| +0,10R | ~1.400 | ~66 |
| +0,25R | ~220 | ~10 |

---
## 2. Dependencia entre operaciones (A)
| | Ops | CRT diarios | Tamaño de grupo (1 / 2 / 3 ops) | Ops en CRT con más de una | Correlación 1ª–2ª |
|---|---|---|---|---|---|
| Oro · cierre | 223 | 191 | 164 / 22 / 5 | 59 (26%) | −0,23 (n=27) |
| Oro · límite | 176 | 152 | 131 / 18 / 3 | 45 (26%) | −0,11 (n=21) |
| BTC (las dos) | 326 / 210 | 326 / 210 | todos de 1 | 0% | — |

- **Contando cada CRT diario como una sola observación:** oro al cierre Ø +0,006 (IC95 [−0,25; +0,27]); oro con límite +0,011 (IC95 [−0,37; +0,40]).
- La correlación dentro de un mismo diario es baja o negativa, así que agrupar casi no cambia el error estándar (0,126 → 0,123).
- **BTC no tiene dependencia dentro del diario**, por la regla del primer 4H.

---
## 3. Robustez temporal (A, solo descriptivo; no se usa para filtrar)
**Por año, Ø neto en R:**
| Año | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Oro cierre | +0,16 | −0,60 | +0,32 | +0,41 | +0,14 | −0,12 | −0,46 | −0,36 | −0,54 | −0,54 | **+0,57** |
| Oro límite | +0,50 | −0,66 | −0,34 | +0,82 | +0,62 | −0,29 | −0,63 | −0,90 | −0,97 | −0,70 | **+1,01** |
| BTC cierre | | | | −0,01 | −0,02 | −0,09 | −0,15 | +0,48 | −0,51 | +0,41 | **−0,82** |
| BTC límite | | | | +0,04 | −0,05 | +0,54 | +0,38 | +1,00 | −0,70 | +0,03 | **−1,38** |

- Cada año tiene entre 7 y 56 operaciones. Con esos tamaños, el error estándar anual es de ±0,4 a ±1,0R.
- **2026, el año que ve TradingView, es el mejor año del oro desde 2019 y el peor de BTC.** Un solo año no representa la estrategia.

**Trimestres calendario con Ø positivo:**
| | Oro cierre | Oro límite | BTC cierre | BTC límite |
|---|---|---|---|---|
| Trimestres positivos | 17 de 43 (40%) | 13 de 43 (30%) | 12 de 32 (38%) | 15 de 32 (47%) |

**Régimen de volatilidad** (ATR14 diario / precio; tercios definidos sobre la misma muestra, solo descriptivo):
| | Baja | Media | Alta |
|---|---|---|---|
| Oro cierre | −0,09 | −0,33 | +0,26 |
| Oro límite | −0,28 | −0,50 | +0,69 |
| BTC cierre | −0,13 | −0,24 | +0,08 |
| BTC límite | −0,24 | −0,32 | +0,49 |

- El tercio de volatilidad alta es el mejor en los cuatro casos.
- **No se convierte en filtro:** sería seleccionar a posteriori, con más de 70 operaciones por grupo y error estándar de ±0,2–0,4R.

---
## 4. Rachas y riesgo (A + C)
| | Racha máx. de pérdidas | DD máx. histórico | R acumulado | Ops/año |
|---|---|---|---|---|
| Oro cierre | 12 | 40,0R | −11,2R | 20,5 |
| Oro límite | 16 | 43,5R | −5,2R | 16,4 |
| BTC cierre | 11 | 40,8R | −30,5R | 41,3 |
| BTC límite | 16 | 59,8R | −5,1R | 26,6 |

**Distribución neta, oro al cierre:**
| ≈ −1R (stop) | 0 a 1R | 1 a 2R | 2 a 4R | más de 4R |
|---|---|---|---|---|
| 126 | 54 | 21 | 10 | 8 |

- El máximo fue +10,3R. El resultado depende de **pocas operaciones grandes**: 18 de 223 aportan más de 2R cada una.
- En la entrada límite del oro hay 125 stops de 176, y el 16% de las operaciones da más de 2R.

**Probabilidad de drawdown en un año de operaciones** (bootstrap de 5.000 secuencias, agrupado por CRT diario):
| | Ops/año | DD ≥ 5R | DD ≥ 10R | DD ≥ 15R | DD ≥ 20R | Racha de pérdidas (mediana / p95) |
|---|---|---|---|---|---|---|
| Oro cierre | 21 | 81% | 28% | 4% | 0% | 4 / 8 |
| Oro límite | 16 | 86% | 34% | 7% | 0% | 5 / 11 |
| BTC cierre | 41 | 98% | 70% | 36% | 15% | 5 / 10 |
| BTC límite | 27 | 100% | 86% | 57% | 32% | 7 / 14 |

Con 0,5% de riesgo por operación, un drawdown de 10R es −5% de la cuenta.

---
## 5. Cierre de la vela 2 contra límite, sobre las mismas señales (A)
| Qué pasó con la orden límite | Oro: señales | Oro: Ø de esas señales al cierre | BTC: señales | BTC: Ø de esas señales al cierre |
|---|---|---|---|---|
| **No se llenó** (el precio no volvió) | 36 | **+0,97** | 115 | **+0,71** |
| **Ambigua** (llenado y TP2 en la misma vela) | 11 | +0,43 | 1 | +0,89 |
| **Se llenó** | 176 | −0,29 (con límite: −0,03) | 210 | −0,54 (con límite: −0,02) |

- **Selección adversa:** la orden límite se pierde justo las señales que mejor rinden, las que se van sin retroceder.
- En las que se llenan con las dos entradas, la límite mejora en **+0,26R** en el oro (IC95 [+0,15; +0,37]) y en **+0,52R** en BTC (IC95 [+0,26; +0,77]). El resultado tiene el mismo signo en 175 de 176 y en 208 de 210.
- **Contando cada oportunidad** (no ejecutada o ambigua = 0R):
  | | Oro | BTC |
  |---|---|---|
  | Cierre de la vela 2 | −0,050R (−11,2R en total) | −0,094R (−30,5R en total) |
  | Límite | −0,023R (−5,2R en total) | −0,016R (−5,1R en total) |
- La diferencia entre las dos entradas por oportunidad **no se puede distinguir de cero**.

---
## 6. Costos
| Concepto | ¿Está incluido? | Datos y sensibilidad |
|---|---|---|
| Comisión y spread (ida y vuelta) | **Sí**, fijo: oro 0,40 USD, BTC 0,10% | Costo medio en R: oro cierre 0,15 (p90 0,27) · oro límite 0,21 · BTC cierre 0,24 · **BTC límite 0,52 (p90 1,05)** |
| Costo +50% / +100% | — | Oro cierre −0,13 / −0,20 · BTC cierre −0,21 / −0,33 |
| Spread real variable (rollover a las 17:00 NY, noticias) | **No** | Dukascopy es solo BID y no hay datos de ASK. En ventas el stop se ejecuta en ASK y no está modelado más allá del costo fijo. |
| Deslizamiento en stops y gaps | **No** | Con 0,10R extra en cada stop: oro cierre −0,107, BTC cierre −0,146 |
| Swaps | **No** | Faltan las tasas del broker. Tenencia mediana 3–5 h, p90 ~24–32 h, 0,2–0,45 noches por operación. Con 0,10 USD/oz por noche en el oro serían unos −0,007R por operación; poco, pero sin datos reales no se puede confirmar. |
| Llenado de la orden límite | Se supone que **tocar = llenar** | Optimista. Medir la cola de órdenes o la penetración del precio requiere datos tick a tick, que no hay. |
| Salida parcial del 50/50 | Costo cobrado una sola vez | Correcto si la comisión es por volumen; con comisión fija por orden, subestima. |

**Todos los costos faltantes juegan en contra.** El expectancy real es **menor o igual** al de la tabla 1.

---
## 7. Sesgo de selección
Cronología de decisiones y con qué datos se tomaron:

| Decisión | Datos usados para elegirla | ¿Se evaluó sobre los mismos datos? |
|---|---|---|
| Reglas del CRT (3 velas, objetivo, invalidación) | Ninguno: definición previa | No |
| Velas clave 1/5/9 NY (oro) | ~2 años de Yahoo (2024–26), confirmado con Dukascopy 2016–26 | **Sí** |
| Barrido < 1/3 y primer 4H (BTC) | 6 filtros probados sobre 2016/19–2026 | **Sí** (además, comparaciones múltiples) |
| Límite 25% / 50% | Varias profundidades probadas, 2016–26 | **Sí** |
| Gestión 50/50 con TP3 diario | Varias gestiones probadas, 2016–26 | **Sí** |
| Corte "fuera de muestra" 2023 | Definido **después** de elegir los filtros con todo el período | El período 2023–26 **ya se había mirado** |
| Validez de 8 h, costos | Supuestos, no optimizados | — |

**Además:**
- Se probaron y descartaron decenas de variantes: cascadas, Asia, SMT, KOD, TBS, inside bar, FVG, frecuencia, stops, reentradas y otras.
- La configuración final es **la mejor de muchas**, elegida sobre los mismos datos. El rendimiento dentro de la muestra está **inflado**, y aun así da cerca de cero con costos.

**Sesgo de anticipación encontrado en el código (no corregido, por consigna):**
- El estado del CRT diario se actualiza con el máximo, mínimo y cierre de la **misma vela de H1** en la que se detecta la señal de 4H.
- En tiempo real, al abrir esa vela, el diario sigue activo: la **alerta salta y el trade se dibuja**.
- En el historial, si el diario toca su objetivo o se invalida durante esa vela, la señal queda como "no alineada" y **no entra en las estadísticas**.
- Las señales excluidas por este motivo en 2016–2026:

  | | Oro cierre | Oro límite | BTC cierre | BTC límite |
  |---|---|---|---|---|
  | Señales excluidas | 8 | 5 | 16 | 13 |
  | Ø de esas señales | **−0,80R** | −1,43R | **−0,99R** | −1,61R |

- **El historial del panel es más favorable que lo que habría vivido alguien siguiendo las alertas.**
- Incluyéndolas: oro al cierre −0,050 → **≈ −0,076R**; BTC al cierre −0,094 → **≈ −0,136R**.

---
## 8. Validación fuera de muestra
- **Ningún dato histórico de oro (2016–2026) ni de BTC (2019–2026) es independiente:** todo se usó para elegir filtros, entradas o gestión.
- **El período de TradingView (2026) también está incluido** en los datos con que se desarrolló la estrategia. No es fuera de muestra.
- **Datos realmente independientes:**
  1. **Operaciones futuras**, desde el 02/12/2026, registradas antes de ver el resultado (la planilla de trades).
  2. Como alternativa parcial, **otros activos que nunca se miraron** (plata, ETH, índices), con las reglas congeladas tal cual. No se hizo, para no seleccionar después de ver.

---
## 9. Bootstrap agrupado por CRT diario (C)
10.000 remuestreos de CRT diarios completos. Distribución del expectancy neto:

| | p2,5 | p5 | Mediana | p95 | p97,5 | P(Ø > 0) |
|---|---|---|---|---|---|---|
| Oro · cierre (2016–26) | −0,28 | −0,25 | −0,06 | +0,16 | +0,20 | **33%** |
| Oro · límite (2016–26) | −0,38 | −0,32 | −0,04 | +0,29 | +0,35 | **42%** |
| BTC · cierre (2019–26) | −0,29 | −0,26 | −0,09 | +0,08 | +0,11 | **18%** |
| BTC · límite (2019–26) | −0,47 | −0,40 | −0,04 | +0,40 | +0,48 | **44%** |
| Oro · cierre (2023–26) | −0,48 | | −0,13 | | +0,35 | 28% |
| Oro · límite (2023–26) | −0,75 | | −0,20 | | +0,65 | 30% |
| BTC · cierre (2023–26) | −0,38 | | −0,11 | | +0,21 | 24% |
| BTC · límite (2023–26) | −0,82 | | −0,33 | | +0,29 | 14% |

"P(Ø > 0)" es la proporción de remuestreos con expectancy positivo. Es una medida descriptiva de incertidumbre, no la probabilidad de que la estrategia tenga ventaja; además, estos valores no incluyen el sesgo de anticipación del punto 7.

---
## 10. Conclusión
**Lo que se puede afirmar:**
1. Con las reglas de v2.1 y los costos por defecto, el expectancy histórico neto es **cercano a cero o negativo** en las cuatro combinaciones: oro −0,05 / −0,03R; BTC −0,09 / −0,02R.
2. Todos los IC95 incluyen el cero, y el límite superior más alto es **+0,46R** (BTC, límite).
3. **Antes de costos**, el expectancy es positivo (+0,10 a +0,50R). Los costos y la selección adversa de la orden límite se lo comen.
4. La entrada límite mejora cada operación ejecutada (+0,26R en oro, +0,52R en BTC) pero pierde las mejores señales. **Por oportunidad, las dos entradas dan lo mismo.**
5. Con 0,5% de riesgo, un drawdown de **10R (−5%) en un año es normal**: 28–34% de probabilidad en el oro, 70–86% en BTC. Las rachas de 8 a 14 pérdidas están dentro de lo esperable.
6. El historial del indicador es **algo optimista**: costos que faltan y anticipación en la alineación con el diario.

**Lo que no se puede afirmar:**
1. **Que la estrategia tenga una ventaja estadística**, ni en el histórico ni en el resultado reciente de TradingView. El IC95 de TradingView va de por lo menos [−0,41; +0,93] (cierre) a [−0,77; +1,67] (límite).
2. Que 2026 represente el comportamiento futuro: para el oro es el mejor año desde 2019; para BTC, el peor de la serie.
3. Que exista una validación fuera de muestra limpia: hoy no hay ningún dato independiente.
4. Que algún horario, régimen o trimestre sea mejor: las diferencias observadas son de la misma muestra y no se usaron.

**Lo que haría falta para afirmar una ventaja:** registrar en tiempo real, con las reglas congeladas, por lo menos unas 220 operaciones si la ventaja real fuera de +0,25R. Eso son unos 10 años de oro, o menos sumando activos que nunca se miraron.

**Limitaciones de esta auditoría:**
- Precios BID de Dukascopy en vez de OANDA.
- Velas de 1H (el orden dentro de la vela se resuelve con las reglas conservadoras).
- Sin datos de spread real, swaps ni tick a tick.
- La muestra de TradingView es solo un total, sin detalle por operación.
