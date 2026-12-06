# MISSION_002 / C4 — Filtro documental de factibilidad: efecto de fin y comienzo de mes en índices

Fecha: 2026-12-06.
Estado: **SOLO DOCUMENTAL Y TEÓRICO.** No se descargaron, abrieron ni analizaron precios. No se usó MT5, no se tocó C6 y no se compró nada.

Autorización: "MISSION_002 / C1 CERRADA Y EVALUACIÓN DOCUMENTAL DE C4". C1 quedó archivada y sus archivos no se modificaron.

**VEREDICTO: NO TESTEABLE.** Cumple los tres criterios de descarte de JARVIS (punto 9).

---

## 1. Evidencia académica

| Trabajo | Muestra | Definición | Efecto publicado |
|---|---|---|---|
| Lakonishok y Smidt (1988), *RFS* | DJIA 1897–1986 | ventana TOM: último día hábil del mes y los 3 primeros del mes siguiente (−1 a +3) | 0,473 % acumulado en los 4 días, contra 0,349 % en todo el mes |
| Ariel (1987), *JFE* | EE. UU. | primera mitad del mes, contra la segunda | rendimientos concentrados al comienzo del mes |
| **McConnell y Xu (2008)**, *Financial Analysts Journal* 64(2) | CRSP 1926–2005; 34 países desde 1990 | TOM −1 a +3 | **VW 1987–2005:** 0,15 % por día en la ventana TOM contra −0,001 % en los otros 16 días; diferencia **t = 3,78**. Subperíodos: 1987–mediados de 1996, 0,17 % (t = 3,63); mediados de 1996–2005, 0,14 % (**t = 2,00**). Aparece en 30 de 34 países. El desvío estándar no es mayor en TOM. |
| **Etula, Rinne, Suominen y Vaittinen (2020)**, *RFS* 33(1), "Dash for Cash" | EE. UU. 1980–2013 (y desde julio de 1995, con liquidación T+3); 25 mercados hasta 2013 | T−8..T−4 (presión vendedora) y T−3..T+3 (reversión y presión compradora) | CRSP VW desde 1995: −17 pb de T−8 a T−4 y +77 pb de T−3 a T+3; **anormal +48 pb** de T−3 a T+3. Correlación negativa entre ventanas en 22 de 25 mercados. |

Fuentes leídas:
- versión de trabajo de McConnell y Xu, 14-07-2006, PDF público (la versión publicada en Purdue es un escaneo sin texto);
- versión de trabajo de "Dash for Cash", 28-12-2017, FoFI 2018, PDF público.

Los números de la tabla salen de esos textos.

**Debilitamiento.**
- McConnell y Xu muestran que el efecto **persistió** después de Lakonishok y Smidt, aunque el estadístico t baja en la segunda mitad (de 3,63 a 2,00).
- No leí una replicación posterior a 2013 con datos comparables. Lo dejo como **incertidumbre**, no lo supongo.
- McLean y Pontiff (2016) encuentran que las anomalías publicadas rinden alrededor de 26 % menos fuera de muestra y 58 % menos después de publicadas. Lo uso como sensibilidad.

## 2. Mecanismo económico

Etula y otros (2020) lo explican con el **ciclo mensual de pagos**:
- **Antes del fin de mes**, los institucionales venden acciones para tener efectivo el día T (salarios, pensiones, cupones). La liquidación es T+3, así que esa venta se concentra hasta **T−4**. Eso deprime los precios.
- **Desde T−3**, la presión se revierte. Luego, el efectivo que entra con el cambio de mes se reinvierte, y los precios suben de T a T+3.

**Consecuencia clave: las ventanas dependen del plazo de liquidación.** El texto dice "T+3 o más corto" y los autores separan los mercados por su ciclo de liquidación. Los cambios de ciclo:

| Mercado | Cambio de ciclo |
|---|---|
| EE. UU. | T+5 a T+3 en junio de 1995; **T+2 desde el 05-09-2017; T+1 desde el 28-05-2024** |
| UE y Reino Unido | T+2 desde el 06-10-2014 |

Hoy el mercado de EE. UU. funciona con **T+1**: las ventanas del mecanismo se habrían corrido respecto de toda la evidencia publicada (T+3) y de todo el período histórico que podemos usar (2016 en adelante está prohibido). **Una estimación histórica no se traslada al régimen actual.**

## 3. Instrumentos y universo

- C4 requiere **índices accionarios** (US500 y, eventualmente, DAX o FTSE). **No están en el universo autorizado** (EURUSD, GBPUSD, XAUUSD). Incluirlos requiere autorización expresa.
- No se eligió ningún índice por resultados.
- Datos de ejecución intradía: Dukascopy da índices CFD solo desde 2011–2013 (por ejemplo, Eurostoxx 50 desde 2011-09-19 y DAX desde 2012-01-19, según tickstory.com), lo que no cubre la mayor parte de 2003–2015.
- Las series diarias gratuitas (S&P 500, FTSE 100) existen desde hace décadas, pero su cobertura no está verificada.

## 4. Observaciones independientes

| Período | Situación |
|---|---|
| hasta 2005 | estudiado por McConnell y Xu (desde 1926) |
| 1980–2013 | estudiado por Etula y otros (25 mercados hasta 2013) |
| **2014-01 → 2015-12** | **único tramo histórico no publicado y permitido: 24 meses** |
| 2016+ | **prohibido** |

Usar otros índices no agrega mucho: Dash for Cash cubre 25 mercados hasta 2013, y los índices están muy correlacionados entre sí.

## 5. MDE teórico y sensibilidad

Archivo `mde_c4.txt`, generado por `mde_c4.py`, con 6 pruebas OK.

**Supuestos:**
- La unidad es el mes. El efecto se mide como d = t / √N de la literatura, con CRSP VW, que es el más cercano a un índice operable.
- Prueba primaria única, de una cola, con α = 0,01 y potencia del 80 %.
- Cuando se usa más de un índice, el N efectivo se calcula con la fórmula de Kish suponiendo una correlación de 0,7 o 0,85. Es un **supuesto**, no una estimación.

**Efecto de la literatura:**
- d = 0,250 en 1987–2005;
- d = 0,187 en la mitad más reciente (1996–2005).

| Muestra | N_ef | MDE d | MDE / efecto (sin contraer) | (−26 %) | (−58 %) |
|---|---|---|---|---|---|
| **Independiente 2014–2015, US500** | 24 | 0,647 | **2,58 – 3,45** | 3,5 – 4,7 | 6,2 – 8,2 |
| Independiente, 3 índices (ρ = 0,7) | 30 | 0,578 | **2,31 – 3,09** | 3,1 – 4,2 | 5,5 – 7,4 |
| Independiente, 3 índices (ρ = 0,85) | 26,7 | 0,613 | **2,45 – 3,28** | 3,3 – 4,4 | 5,8 – 7,8 |
| 1987–2015, solo replicación (ya publicado) | 348 | 0,170 | 0,68 – 0,91 | 0,9 – 1,2 | 1,6 – 2,2 |

**Pruebas múltiples.** Con las 3 variantes de ventana de la literatura (TOM −1..+3; T−3..T+3; T..T+3) y Bonferroni, el MDE independiente sube a d = 0,726.

**Confirmación prospectiva** (para que el MDE iguale el efecto, con un índice):

| Efecto supuesto | Tiempo necesario |
|---|---|
| Publicado, sin contraer | 13 a 24 años |
| Con −26 % | 24 a 44 años |
| Con −58 % | 76 a 135 años |

Además, los datos prospectivos estarían en el régimen T+1, que no es el estudiado.

## 6. Costos de mantener la posición varios días

Todo lo que sigue es **supuesto, no verificado para FundedNext**. No se redujeron costos para que cierre la cuenta.

- **Financiación (swap) de un CFD de índice largo:** típicamente tasa de referencia más un recargo. No conozco el swap de los índices de FundedNext: `symbol_info` de C6 solo cubre FX y oro, y **no se modifica C6** para medirlo.
  - Con una tasa de referencia del 5 % y un recargo del 2,5 % anual, el costo es de unos 2 pb por noche. Una tenencia de T−4 a T+3 son unas 6–7 noches, incluido un fin de semana con swap triple: **12–15 pb**.
  - Los efectos de la literatura son **en exceso de la tasa libre de riesgo**, así que lo que hay que descontar es solo el recargo: unos 4–5 pb, más el spread.
- **Spread:** desconocido para FundedNext. En un CFD de US500 suele ser del orden de 1 pb por lado. Los gaps de fin de semana y de apertura no son un costo medio, pero aumentan la dispersión.
- **Margen bruto según la literatura:** +48 pb anormales (Dash for Cash) o unos 60 pb (4 × 0,15 %, McConnell y Xu) por mes, contra unos 6–15 pb de costo supuesto.
  - **En la muestra publicada, el margen parece razonable.**
  - Fuera de muestra, con la contracción esperada, el bruto baja a 20–45 pb y el margen se estrecha. No es posible validarlo con datos independientes (punto 5).

## 7. Compatibilidad con una cuenta de fondeo

- **Riesgo fijo del 1 %.** El rendimiento de 4–7 días de un índice tiene un desvío del orden del 2–3 % (supuesto). La literatura mide una tenencia **sin stop**.
  - **Con stop**, la regla deja de ser la de la literatura y su expectativa no está documentada.
  - **Sin stop**, el riesgo por operación no está acotado al 1 %, y un gap de fin de semana puede superarlo.
- **Expectativa en R.** Si se toma el efecto publicado sin contraer, con un stop del orden de un desvío, el resultado esperado está alrededor de 0,15–0,25 R bruto por mes, unos 2–3 R por año antes de costos y contracción. A ese ritmo, un objetivo de fase de evaluación lleva varios años, **incompatible con los plazos y reglas habituales de un desafío**.
- **Límites de pérdida diaria y total.** Las posiciones de varios días abiertas en fines de semana y en eventos (NFP suele caer en T+1 a T+5) exponen al límite diario por gaps. Las reglas de FundedNext sobre mantener posiciones en fin de semana **no fueron verificadas** para el tipo de cuenta.

## 8. Limitaciones

1. Los efectos usados vienen de **versiones de trabajo** públicas (2006 y 2017), no de las versiones publicadas completas, que son de pago y no se compraron.
2. No se leyó ninguna replicación posterior a 2013 con datos comparables.
3. Correlaciones entre índices, volatilidades y costos: **supuestos declarados**, sin datos propios.
4. El régimen de liquidación T+1 actual vuelve inaplicable cualquier ventana calibrada con T+3.

## 9. Veredicto: NO TESTEABLE

| Criterio de JARVIS | Resultado |
|---|---|
| MDE > 2 × efecto de la literatura | **Sí.** Datos independientes y permitidos (2014–2015): 2,3–3,5 × sin contraer y 3,1–8,2 × con contracción. Prospectivo: más de 13 años, en otro régimen. |
| Efecto bruto sin margen razonable para costos | **Indeterminado fuera de la muestra publicada.** Dentro de ella hay margen, pero no se puede validar en forma independiente. |
| Tenencia incompatible con las restricciones de fondeo | **Sí.** Tenencia de 4–7 días con fines de semana; sin stop, el riesgo no está acotado al 1 %; con stop, deja de ser la regla documentada; el ritmo esperado es de unos 2–3 R por año. |

**Recomendación: ARCHIVAR C4 COMO NO TESTEABLE.** No se modificaron la ventana, los instrumentos ni el período para buscar potencia.

**Observación para la estrategia de MISSION_002.** C1 y C4 fallan por la misma razón estructural: los efectos de calendario mensual dan unas 12 observaciones por año, y casi todo el historial permitido (≤ 2015) ya está en la literatura. Los candidatos que sigan deberían tener **muchas observaciones independientes por año** (eventos diarios o intradía) y un tramo histórico **no estudiado** por la literatura, o quedarán en la misma situación.

## 10. Referencias

- Lakonishok, J. y Smidt, S. (1988). Are seasonal anomalies real? A ninety-year perspective. *Review of Financial Studies* 1(4), 403–425.
- Ariel, R. A. (1987). A monthly effect in stock returns. *Journal of Financial Economics* 18(1), 161–174.
- McConnell, J. J. y Xu, W. (2008). Equity returns at the turn of the month. *Financial Analysts Journal* 64(2), 49–64. Versión de trabajo del 14-07-2006.
- Etula, E., Rinne, K., Suominen, M. y Vaittinen, L. (2020). Dash for Cash: Monthly market impact of institutional liquidity needs. *Review of Financial Studies* 33(1), 75–111. Versión de trabajo del 28-12-2017.
- McLean, R. D. y Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance* 71(1), 5–32.
- Ciclos de liquidación: SEC, T+2 (2017) y T+1 (2024); CSDR de la UE, T+2 desde octubre de 2014.
