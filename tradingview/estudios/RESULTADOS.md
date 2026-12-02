# Estudios CRT (oro y BTC, ~2 años de velas de 1H, Yahoo: GC=F y BTC-USD)

Reglas comunes: entrada al cierre de la vela 2, stop en la mecha (−1R), objetivo el extremo
opuesto (TP2) o el 50% del rango (TP1). Si stop y objetivo caen en la misma vela de 1H → pérdida.

## Cascadas (`casc.py`)
Acierto a favor vs en contra: D→4H oro 42% vs 39%, BTC 48% vs 38%. W→D BTC 41% vs 34% (pocos casos).
4H→1H y W→4H casi sin diferencia. Ninguna cascada da ventaja mecánica (Ø ≈ 0R).

## Velas clave y objetivos (`clave.py`, `e1.py`)
Oro alineado: vela clave 45% vs no clave 39% (Ø −0.01R vs −0.08R). TP1 se alcanza ~60%, TP2 ~42%.
Entrada 1 (retesteo del CRT H/L): 17–22% de acierto, peor que entrar al cierre de la vela 2.

## Asia (`asia.py`, `asia2.py`)
- Londres/NY barre al menos un lado de Asia el 99% de los días; los dos lados 40% (oro) / 44% (BTC).
- Tras barrer el primer lado, llega al otro lado el mismo día: 40% (oro) / 45% (BTC).
- Con CRT diario activo, el primer barrido va contra el diario 52% (oro) / 44% (BTC): moneda al aire.
- CRT 4H después de barrer Asia contraria: NO mejora (TP1 58% vs 66–68% cuando no la barrió).
- Modelo puro "barre Asia y vuelve adentro": oro ≈ 0R. BTC +0.37R pero depende de 5 operaciones con
  stop minúsculo; con colchón/costos realistas ≈ +0.08R (IC95 incluye 0). Sin ventaja robusta.

## SMT (`smt.py`) — oro vs plata (SI=F) y vs DXY (inversa); BTC vs ETH
Sin ventaja robusta. Oro 4H alineado: TP1 Ø −0.07R con SMT DXY vs −0.22R sin (ambos negativos).
BTC 4H alineado con SMT ETH: +0.12/+0.16R pero cambia de signo entre años (+0.26 / −0.07).
BTC CRT diario con SMT ETH: PEOR (TP2 31% vs 48% sin SMT).

## Precio de apertura (`apertura.py`) — Power of 3 / Judas
CRT 4H confirmado del "lado caro" (venta sobre la apertura diaria, compra debajo): acierto TP1 menor
(oro 54% vs 67%, BTC 62% vs 71% alineados). Ø ≈ 0 en ambos lados. La teoría no se confirma.

## Patrón que se repite
Los CRT que se confirman cuando el precio YA se mueve a favor (no barrió Asia contraria, lado
"barato" de la apertura) llegan más seguido al TP1 (66–76% vs 51–62%), pero con menor R:R → Ø ≈ 0.

## Estudio largo (`estudio_largo.py`, `tipos_crt.py`) — Dukascopy 1H: oro 2016–2026, BTC 2019–2026; velas diarias Yahoo: oro desde 2000, BTC desde 2014
- Ningún modelo mecánico gana solo: todo ≈ 0R (miles de casos, IC95 alrededor de 0).
- Cascadas (TP2): oro D→4H a favor 42% vs en contra 42%; BTC D→4H 46% vs 44%; BTC W→D 44% vs 38%.
  Lo que en 2 años parecía fuerte (BTC D→4H 48% vs 38%) se achica con 8 años.
- Oro vela clave 1/5/9 NY (D→4H a favor, TP2): 47% · Ø +0.02R vs no clave 38% · Ø −0.12R. El filtro más estable.
- Inside bar vs 3 velas: sin mejora en 1H (oro D −0.09R, 4H +0.12R n.s.; BTC D +0.05R, 4H +0.03R). Con velas
  diarias desde 2000 el oro mostraba +0.39R pero negativo en el último tercio → no se sostiene.
- TBS + Model #1 en 1H: a favor del CRT rinde mejor que el mismo patrón en contra (control):
  D→1H oro −0.05 vs −0.22R, BTC −0.13 vs −0.20R; 4H→1H oro +0.05 vs −0.02R, BTC +0.02 vs −0.09R.
  O sea, la dirección del CRT SÍ informa, pero la entrada en 1H no alcanza para ganar sola
  (la lámina pide 4H→5m / 1H→1m, que no se pudo medir con 10 años de datos).

## Objetivo diario como TP3 (`tp3_diario.py`) y stop detrás del CRT H/L (`stop_crt.py`)
- CRT 4H a favor del diario llega al objetivo diario antes del stop: oro (velas clave) 24%, BTC 19%.
- Mejor gestión: 50% en TP2 + stop a la entrada + 50% al objetivo diario → oro +0.08R, BTC +0.06R.
- Stop detrás del CRT H/L (en vez de la mecha): duplica el R:R pero baja el acierto (TP2 47%→34% oro,
  46%→35% BTC; TP3 24%→14% oro) y el resultado empeora (oro −0.02R vs +0.08R; BTC +0.02R vs +0.06R).

## Entrada límite en retroceso hacia la mecha (`entrada_limite.py`, stop igual en la Liquidez, gestión 50/50)
- Oro (velas clave): cierre vela 2 +0.08R · límite 25% +0.10R (se llena 75%) · límite 50% −0.07R (62%).
- BTC: cierre vela 2 +0.06R · límite 25% +0.09R (78%) · límite 50% +0.24R IC95 [0.00,+0.51] (65%),
  positivo en los tres tercios pero cayendo (+0.54 / +0.17 / +0.01).

## Entradas en CRT DIARIO a favor del SEMANAL (`w_d.py`, TP2 = obj D, TP3 = obj W)
- Pocos casos: oro 133 en 11 años, BTC 100 en 8 (~1 por mes). Llegan al objetivo semanal 25% / 22%.
- Gestión 50/50 al cierre de la vela 2: oro +0.06R, BTC +0.05R, con IC95 muy anchos y tercios que cambian de signo.
- Oro: el CRT diario EN CONTRA del semanal rindió más (+0.23R) que a favor (−0.05R a TP2) → alinear no ayuda.
- Entrada límite en el diario: oro 50% +0.18R (inestable); BTC 50% −0.43R → no usar en diario.

## Reentrada con CRT de 1H mientras el 4H alineado sigue activo (`reentrada_1h.py`)
- Oro (4H en vela clave): 1H a favor dentro del 4H activo → TP del 1H 47% · +0.09R; gestión 50/50 +0.13R
  (IC95 incluye 0, tercio del medio negativo). Control (1H a favor del D sin 4H activo): 40% · −0.07R.
- BTC: sin mejora (−0.07R vs control −0.03R).
- Ojo: "activo" = el 4H todavía no tocó su objetivo. Después del TP2 del 4H, la reentrada cae en el grupo control.

## 6 filtros (`filtros6.py`, CRT 4H a favor del D, gestión 50/50)
- Barrido (mecha más allá del CRT H/L): grande (≥ ~1/3 del rango) es el peor en los dos (oro −0.08R, BTC −0.05R).
- Edad: en BTC el 1er 4H a favor de cada CRT diario +0.18R (IC95 > 0, los 3 tercios positivos); el 2do −0.12R.
- Combinado: oro barrido < 1/3 → +0.16R (vs +0.08R); BTC barrido < 1/3 + 1er 4H → +0.24R IC95 [+0.04,+0.48]
  (tercios +0.35/+0.30/+0.09); los descartados −0.05R.
- Dónde cierra la vela 2 y rango vs ATR: sin regla clara. Salida por tiempo: no cambia nada. Viernes: casi nada.

## Key level (`key_level.py`): el barrido de la vela 2 además tomó PDH/PDL o PWH/PWL
- Oro (vela clave, barrido < 1/3): no suma (pocos casos: 24 con PDH/PDL, inestables).
- BTC: barrió PDH/PDL +0.29R (105) y PWH/PWL +0.19R (172) vs +0.08R sin nivel; los 3 tercios positivos
  pero IC95 incluye 0 y el último tercio cae (+0.04). Tendencia, no regla.

## BTC "primer 4H" (`primer4h.py`)
- A (primer alineado del CRT diario; si falla calidad no hay trade): 338 ops · +0.24R (sin costos).
- B (primer alineado que pasa la calidad): 387 ops · +0.20R (sin costos).

## Fuera de muestra y costos (`oos_costos.py`) — gestión 50/50, costos: oro 0.40 USD, BTC 0.10% ida y vuelta
- Oro (vela clave + barrido): desarrollo 2016–22 +0.22R sin costos / +0.03R con costos;
  fuera de muestra 2023–26 +0.02R / −0.05R. Límite 25%: −0.03R / −0.11R fuera de muestra.
- BTC (barrido + 1er 4H): desarrollo +0.25R / +0.03R; fuera de muestra +0.23R sin costos / −0.04R con costos.
  Límite 50%: fuera de muestra +0.23R sin costos / −0.31R con costos (el stop chico hace que los costos pesen mucho).
- Conclusión: la estructura se sostiene sin costos en BTC, pero con costos realistas ningún modelo mecánico gana.

## EURUSD / GBPUSD · apertura de NY a 1:1 (fx_ny.py, resultado_fx_ny.txt)
Idea tomada de un trader de Instagram (EURUSD+GBPUSD, 10 pips de stop, 1:1, apertura NY).
CRT diario activo a las 07 NY (+ variante con 4H alineado), gatillo CRT de M5 entre 07 y 11 NY, 1:1, gestión en M1.
- EURUSD: sin ventaja. A favor del diario 46% (2020-22) / 52% (2023-26); en contra 56% / 44%: se invierte.
  D+4H: 36% (22 ops) → 77% (22 ops): ruido de muestra chica.
- GBPUSD, stop 10 pips: a favor del diario +0.11R / +0.06R bruto vs en contra −0.12R / −0.01R. Única señal de dirección
  consistente, pero con 0.7 pips de costo queda +0.04R / −0.01R → fondeo 21-43%, igual que una moneda (30-34%).
- Stop en la mecha de M5 (4-5 pips): el costo se come 0.15R por trade → todo negativo.
Conclusión: el CRT D/4H no le da a la entrada de NY a 1:1 una ventaja que sobreviva a los costos.

## Patrón del trader: barrido en NY y reversión, 10/10 pips (fx_barrido.py, resultado_fx_barrido.txt)
Niveles Asia / Londres / día anterior, gatillo M5 que barre y cierra adentro entre 07 y 11 NY, 1:1 de 10 pips, costo 0.7 pips.
24 combinaciones (par × nivel × filtro CRT D): NINGUNA positiva con costos en 2020-22 Y en 2023-26 a la vez.
Mejor en desarrollo: GBPUSD cualquier nivel a favor del CRT D, 59% / +0.11R → 2023-26 49% / −0.10R (se da vuelta).
Mejor en 2023-26: GBPUSD Londres en contra, 55% / +0.03R → 2020-22 51% / −0.06R.
Conclusión: el barrido en NY a 1:1 fijo, medido mecánicamente, gana ~45-55% (azar) y pierde el costo.

## FVG de 1H como reentrada hacia el objetivo diario (fvg.py, resultado_fvg.txt)
Entrada límite en el borde del FVG, stop más allá de las velas que lo forman (costo ≤ 0.15R), objetivo diario o 2R.
- Oro: a favor del CRT D rinde mejor que en contra (2R: +0.04 / −0.02R vs −0.15 / −0.12R), pero 2023-26 no es positivo.
- BTC: a favor del CRT D rinde PEOR que en contra. Ninguna variante positiva en los dos períodos.
Conclusión: el FVG mecánico no da ventaja; sirve como zona visual para la ejecución discrecional.
