# MISSION_002 — Búsqueda documental de nuevos candidatos

Fecha: 2026-12-06. Fase **solo documental**: no se descargaron ni abrieron precios, no hubo backtests ni optimización, C6 no se tocó, no se compró nada y ningún registro anterior se modificó.
Universo: EURUSD, GBPUSD, XAUUSD (sin ampliar).
MDE: `mde_m002.py` (sin precios), con 11 pruebas OK. Prueba única de una cola, α 0,01, potencia 80 %.
Regla de JARVIS: **MDE > 2 × efecto esperado → NO TESTEABLE.**

## Resultado

**Ninguno de los 5 candidatos supera los filtros: no hay un candidato suficientemente sólido.**

El motivo común es el criterio 8:
- El único tramo histórico limpio del proyecto es el intradía de Dukascopy 2003–2015 (`REGISTRO_CONTAMINACION_DATOS.md`).
- Para los efectos intradía de FX y oro con evidencia académica y réplicas, ese tramo **ya está dentro de las muestras publicadas**. Por ejemplo, Krohn, Mueller y Whelan cubren 1999–2018.
- Por lo tanto, hay **0 días históricos independientes** y el MDE es infinito.

Además, los candidatos de FX (A, B y C) son, en mayor o menor medida, reglas de **hora × señal**, una familia vetada por la prohibición 6.

## Tabla comparativa

| | A. Reversión alrededor de los fixes | B. Estacionalidad por hora de mercado | C. Reversión posterior al fix de Londres | D. Oro: noche positiva, día negativa | E. Fuga del fixing PM del oro |
|---|---|---|---|---|---|
| **Referencia** | Krohn, Mueller y Whelan, *Foreign Exchange Fixings and Returns Around the Clock*, JF 2024 (WP 2020) | Ranaldo 2009, JBF 33; Breedon y Ranaldo 2013 | Melvin y Prins 2013 (WP; JFM 2015), ec. 5; Evans 2018, JBF 87 | Blose y Gondhalekar 2014, AEL 21; Blose, Gondhalekar y Kort 2018, JEF 42 | Caminschi y Heaney 2014, JFM 34 |
| **Mecanismo** | Riesgo de inventario de los dealers: compran USD antes del fix para cubrir órdenes de clientes y lo devuelven después. Es concreto | Segmentación: la moneda local se deprecia en su propio horario por la demanda de los locales. Es débil y descriptivo | Presión de órdenes al fix (más fuerte en fin de mes) y reversión posterior. Es concreto, pero se apoya en la era de la manipulación | "El oro abre caro". Conductual y vago | Filtración de información del fixing telefónico entre 5 bancos. Concreto, pero **el régimen terminó el 2015-03-20** (LBMA Gold Price, subasta electrónica) |
| **Instrumentos** | EURUSD, GBPUSD | EURUSD, GBPUSD | EURUSD, GBPUSD | XAUUSD | XAUUSD |
| **Frecuencia** | 1 por día y por par (≈ 250 al año) | 1 por día | 1 por día | 1 por día | 1 por día |
| **Datos históricos** | Dukascopy BID/ASK 2003+, gratis | Ídem | Ídem | Dukascopy XAUUSD | Sin datos del estado del fixing; el régimen ya no existe |
| **Período realmente independiente** | **Ninguno** (muestra 1999–2018) | **Ninguno**: Ranaldo usa 1993–2005 y Krohn cubre 2006–2015 | **Ninguno**: MP 2004–2012, Evans "una década", Krohn 1999–2018 | **Ninguno verificable** (1985–2012 más la extensión de 2018) | **Ninguno**, ni histórico ni prospectivo |
| **Efecto publicado** | DOL post fix de Londres 1,9 pb/día (t ≈ 5,5 → d ≈ 0,078); pre fix 1,7 pb/día (t ≈ 4,1); Sharpe neto 0,65 en EUR con costos "conservadores" | Magnitud diaria no verificada en texto completo | R² 1,9 % (\|ρ\| ≈ 0,14); reversión del 34 % del movimiento de la hora previa, más 39 % en fin de mes | "Significativo", sin magnitud accesible (paywall) | No aplicable hoy |
| **MDE teórico** | Histórico: ∞. Prospectivo, para MDE ≤ 2 × efecto: 1,7 años sin contraer, 3,0 años con −26 % y 9,4 años con −58 % (un par solo necesita más) | Sin cálculo (efecto no verificado); histórico ∞ | Histórico: ∞. Prospectivo: 0,4–0,5 años sin contraer y 2,5–3,0 años con −58 % | Histórico ∞; sin magnitud | No testeable |
| **Costos y ejecución** | **Crítico**: ≈ 2 pb/día brutos contra spread y comisión de FundedNext (desconocidos; C6 los iba a medir). Hay 2 entradas por día en horario fijo | Similar a A; efecto probablemente menor | Moderado. La tenencia es 16:00 → 12:00 del día siguiente (cruza el rollover, con swap FX de 0 según la factibilidad del 06/12) | **Crítico**: estar comprado de noche paga un swap de −57,94 por lote y por noche (factibilidad del 06/12) | — |
| **Riesgo de sobreajuste y contaminación** | Alto: la ventana horaria es una variación de **hora × señal** (prohibición 6) y efecto ya muy publicado | Alto: es exactamente **hora × señal** | Alto: **hora × señal** (hora fija más el signo de la hora previa). Además, el régimen cambió en 2015 (ventana de 5 min, multas a los bancos) | Medio y alto: hay CRT y patrones diarios del oro ya contaminados | — |
| **Compatibilidad con el fondeo** | Buena: intradía, riesgo del 1 %, pérdida diaria acotada | Buena | Media: mantiene una posición de noche | Mala por el swap y el gap | — |
| **Veredicto preliminar** | **DESCARTAR** | **DESCARTAR** | **DESCARTAR** como histórico (ver nota) | **DESCARTAR** | **DESCARTAR** |

## Cómo se aplicaron los 10 criterios

1. **Observaciones por año.** Todos los candidatos cumplen, con alrededor de 250 por año. Es la mejora frente a C1 y C4, que tenían unas 12.
2. **Evidencia académica.** A, C y D la tienen, con réplicas en A y C. B es débil. E está obsoleto.
3. **Mecanismo económico.** Es concreto en A y C. Es descriptivo en B y vago en D. En E ya no existe.
4. **Datos BID/ASK gratis.** Los hay para A, B, C y D. No los hay para E.
5. **Ventana intradía y tenencia limitada.** Cumplen A y B. C mantiene la posición de noche. D tiene una pata nocturna. E no aplica.
6. **Límites de pérdida diaria y total.** Cumplen A, B y C. D falla por el swap y el gap.
7. **Costos desde el diseño.** Es un riesgo crítico en A y B (efecto de pb contra costos desconocidos) y en D (swap).
8. **Muestra no usada para descubrir la hipótesis.** **Fallan los 5**: hay 0 días independientes en 2003–2015 y 2016+ está contaminado o prohibido.
9. **MDE antes de los precios.** Se calculó (`salida/mde_m002.txt`). En histórico es ∞ para todos.
10. **MDE > 2 × efecto.** En histórico, todos son NO TESTEABLE.

## Nota para la decisión de JARVIS (no es una recomendación de actuar)

Según el propio registro de contaminación, la única confirmación limpia que queda es **prospectiva**: datos posteriores al preregistro.

En esa vía, C es el único efecto cuyo MDE se alcanza en un plazo razonable: entre 0,4 años sin contraer y 3 años con −58 %. A necesita entre 1,7 y más de 9 años.

Sin embargo, C tiene tres problemas:
- choca con la prohibición 6 (hora × señal);
- su evidencia viene sobre todo de la era anterior a la reforma de 2015, cuando los bancos operaban de forma colusoria alrededor del fix, y el efecto pudo haber desaparecido;
- sus costos reales en FundedNext se desconocen hasta que C6 los mida.

Decidir si C puede ser una excepción a la prohibición 6 y pasar a una fase prospectiva le corresponde solo a JARVIS. Esta entrega no la propone como ganador.

## Límites de esta revisión

- No leí el texto completo de Ranaldo 2009, Breedon y Ranaldo 2013, Blose et al. 2014/2018, Evans 2018 ni Caminschi y Heaney 2014. Usé resúmenes y citas, y esas magnitudes figuran como "no verificadas".
- El d de Krohn et al. corresponde a un portafolio de 9 monedas (DOL). Un par solo tiene más ruido, así que su MDE prospectivo sería peor.
- Quedaron sin revisar el momentum intradía de FX (Elaut et al. 2018) y los anuncios macro (Andersen et al. 2003). Los anuncios necesitan datos de consenso, que suelen ser pagos, y las ventanas CPI, NFP y FOMC de 2018+ ya están contaminadas por H3 y D6.

## Archivos (sha256)

| Archivo | sha256 |
|---|---|
| `mde_m002.py` | c59cd97052d495c2d6686380974a31c971c5c649485a9dcd66cc9388f0f351cb |
| `test_mde_m002.py` (11 pruebas OK) | ecbb28693999cba573aad652c2aac2d1efbbb23f7ab0dfc9d25d043bca6c31ad |
| `salida_test_m002.txt` | 5a8c87e001bda61f4de7222d1304ef9b970eef075e21c4b968433e0e40eaab8b |
| `salida/mde_m002.txt` | 4b33b4fce1507b9109c707486f5ebba9665ed8d9bcec025ea06277b743c60a37 |
