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
