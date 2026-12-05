# Mission 001 — entregables pedidos en la ronda 2

Fecha: 2026-12-05. No se compraron datos ni servicios. El riesgo se mantuvo fijo en 1 %.

## 1. Auditoría matemática del simulador de fondeo
- Archivo: `simulador_fondeo.py`. Resultados: `resultado_simulador_fondeo.txt`.
- Simula **trayectorias completas**, operación por operación. No usa la fórmula de la ruina del jugador.
- Reglas FundedNext Stellar 2-Step, leídas en help.fundednext.com el 2026-12-05:
  - objetivo 8 % (fase 1) y 5 % (fase 2);
  - pérdida diaria máxima 5 % del saldo inicial, con chequeo previo de la peor pérdida posible;
  - pérdida máxima 10 %;
  - mínimo 5 días por fase, con días de relleno de 0,01 lote;
  - corte técnico de 1.500 días por fase (resultado "abierta"). En la práctica fue 0 %.
- Supuestos de la operación:
  - riesgo fijo 1 % del saldo inicial;
  - pago +G R / −1 R, con acierto p = (1+E)/(1+G);
  - costo fijo c R por operación;
  - slippage en las pérdidas de |N(0,s)| R;
  - K operaciones por día, independientes entre sí (esto es optimista).
- Número de simulaciones: **20.000** por configuración en la verificación y **10.000** en la sensibilidad.
- Error estándar: ≈ 0,35 puntos con 20.000 simulaciones y ≈ 0,5 puntos con 10.000.
- Contraste con la fórmula cerrada a expectativa neta 0: simulación 36,3–37,2 % contra fórmula 37,0 %. Coinciden.

### Verificación de lo que había dicho (expectativa neta +0,05R, 1 operación por día, sin slippage)
| Perfil | Acierto | Pasa | Falla por pérdida máxima | Falla por pérdida diaria | Días (mediana / p90) |
|---|---|---|---|---|---|
| +0,5 / −1 | 71,3 % | **83,3 %** | 16,7 % | 0 % | 175 / 372 |
| +1 / −1 | 53,5 % | 62,9 % | 37,1 % | 0 % | 104 / 228 |
| +2 / −1 | 35,7 % | **47,4 %** | 52,6 % | 0 % | 56 / 124 |

**El 83 % y el 47 % se confirman.** El costo de un perfil +0,5/−1 es el tiempo: necesita unos 3 veces más días que uno +2/−1.

## 2. Sensibilidad del perfil de pago (costo 0,02R)
| Exp. neta | Perfil | Sin slip, 1/día | Slip 0,1R, 1/día | Slip 0,1R, 3/día | Racha de pérdidas p95 | Drawdown p95 |
|---|---|---|---|---|---|---|
| 0 | +0,5/−1 | 37,2 % | 17,1 % | 17,1 % | 6 | 16,9 % |
| 0 | +1/−1 | 36,3 % | 20,1 % | 20,1 % | 9 | 16,9 % |
| 0 | +2/−1 | 34,6 % | 23,2 % | 23,2 % | 12 | 17,0 % |
| +0,03 | +0,5/−1 | 67,5 % | 43,4 % | 43,4 % | 6 | 15,4 % |
| +0,03 | +1/−1 | 52,7 % | 33,0 % | 33,0 % | 9 | 16,3 % |
| +0,03 | +2/−1 | 42,8 % | 29,6 % | 29,6 % | 12 | 16,7 % |
| +0,05 | +0,5/−1 | 83,2 % | 63,8 % | 63,8 % | 6 | 14,2 % |
| +0,05 | +1/−1 | 62,6 % | 42,7 % | 42,7 % | 8 | 15,8 % |
| +0,05 | +2/−1 | 47,9 % | 34,1 % | 34,1 % | 12 | 16,6 % |
| +0,10 | +0,5/−1 | 97,6 % | 93,3 % | 93,3 % | 5 | 10,5 % |
| +0,10 | +1/−1 | 82,5 % | 67,4 % | 67,4 % | 8 | 14,1 % |
| +0,10 | +2/−1 | 60,9 % | 47,0 % | 47,0 % | 11 | 15,7 % |

**Lectura:**
1. **El slippage es el enemigo principal.** 0,1R de desvío en el stop cuesta en promedio ≈ 0,08R por pérdida. Con +0,05R, eso baja el perfil +0,5/−1 de 83 % a 64 %. Un perfil +0,5/−1 pierde más a menudo, así que sufre más el slippage en proporción: la ventaja relativa entre perfiles se achica, pero no se invierte.
2. **Operar 3 veces por día no cambia la probabilidad, solo el tiempo.**
   - La secuencia de operaciones es la misma, y la pérdida diaria nunca se activa: 3 pérdidas de ~1,1 % no llegan a 5 %.
   - Esto supone operaciones independientes. Si están correlacionadas dentro del día, la probabilidad baja. Queda pendiente simularlo con remuestreo por bloques de días reales.
3. **Costos** (perfil +1/−1):

   | Costo por operación | Exp. bruta 0 | Exp. bruta +0,05R |
   |---|---|---|
   | 0 | 37,2 % | 62,0 % |
   | 0,02R | 26,9 % | 52,7 % |
   | 0,05R | 16,0 % | 36,8 % |
   | 0,10R | 5,2 % | 16,3 % |

   **Un stop chico (costo alto en R) destruye la prueba.**
4. **El riesgo no se optimizó.** Siempre 1 %.

## 3. Viabilidad de los datos macro
| Necesidad | Fuente | Estado |
|---|---|---|
| Fechas/horas oficiales del CPI y del empleo | BLS (calendarios de publicación) | Públicas y gratis |
| Fechas FOMC y horario del comunicado (14:00) y de la conferencia (14:30) | Reserva Federal (calendario FOMC) | Públicas y gratis |
| Fechas del PCE | BEA | Públicas y gratis |
| **Primera publicación** (no revisada) | ALFRED (vintages de FRED, Fed de St. Louis) | Públicas y gratis. Hay que usar el vintage del día del dato, no la serie actual (el NFP se revisa dos veces) |
| **Consenso previo al dato** | Forex Factory (vía el proveedor `forexfactory-com`) | **Hay historia en 2018.** Ejemplo: 13/03/2018 CPI m/m, forecast 0,2 %, actual 0,2 %, previo 0,5 %, horario 12:30 UTC, impacto alto. Trae también el campo de revisión |
| Consenso Bloomberg / LSEG (Refinitiv) | Terminal Bloomberg (ECO), Refinitiv Eikon | Pago y caro (miles de USD al año). No se pide |

**Riesgos de Forex Factory que no puedo descartar todavía:**
- No sé si el "forecast" que muestra hoy para 2018 es el que mostraba **antes** del dato o si fue editado después. Es un problema de punto en el tiempo.
- Es un consenso propio de FF, no necesariamente el de Bloomberg.

**Prueba de control propuesta (gratis, antes de correr nada):**
- Comparar una muestra de 20–30 eventos 2018–22 del forecast de FF contra el consenso citado en **notas de prensa publicadas antes del dato**: previas de Reuters/MarketWatch, con fecha visible y archivadas en la Wayback Machine.
- Si coinciden en ≥ 90 % de los casos (diferencia ≤ 1 décima o ≤ 15 mil nóminas), se acepta FF con la limitación declarada.
- Si no coinciden, H1, H2 y H4 se declaran **no testeables**, y H3 (FOMC, sin consenso) sigue sola.

**Hueco de datos de precio:** el M1 de FundedNext que tenemos empieza en 2024. Para el período de investigación 2018–22 hace falta M1 del oro desde 2018:
- JARVIS tiene XAUUSD M5 desde 2021, insuficiente;
- Dukascopy gratis, lento por la limitación de descargas;
- el export M1 de otro broker MT5 con historia larga.

## 4. Proveedores de order flow (GC/MGC) — informe preliminar, sin compras
| Proveedor | Qué da | Lado del agresor | Historia | Tiempo real | Costo |
|---|---|---|---|---|---|
| **Databento** | Trades, MBP-1/10, MBO de CME (datos de origen) | Sí (campo `side`) | Desde 2010 | Sí (pago aparte) | Por uso, USD/GB. Crédito gratis de 125 USD. **Cotizable exacto y gratis con `metadata.get_cost` antes de bajar nada** |
| CME DataMine | Datos oficiales del exchange (Time & Sales, MBO) | Sí | Muy larga | No (histórico) | Caro, por paquete. Pensado para instituciones |
| Sierra Chart + Denali | Ticks con agresor para sus usuarios | Sí | Varios años de ticks descargables | Sí | Suscripción mensual baja + tarifa de datos del exchange |
| NinjaTrader / Rithmic / CQG | Ticks en vivo; el historial depende del broker | Sí (Rithmic/CQG) | Limitada (meses) | Sí | Cuenta de futuros + tarifas del exchange |
| AlgoSeek / TickData | Histórico limpio para investigación | Sí | Larga | No | Cientos a miles de USD por paquete |

**Recomendación:** si H1–H4 o el presupuesto lo justifican, **cotizar con Databento**: GC trades 2018–2022, solo el schema `trades`, no el libro. El costo cotizado se presenta antes de gastar.
- Para operar en vivo, el flujo real de GC llega por Sierra/Rithmic, y la ejecución sigue en XAUUSD de FundedNext.
- Diferencia CFD/futuro: base, horario y retardo. Hay que medirla.
- Las cifras de costo de esta tabla son órdenes de magnitud, **no cotizaciones**.

## 5. Diseño de las 5 primeras hipótesis y experimento A/B/C/D
En `PREREGISTRO_H1_H5.md`:
- H1 CPI continuación
- H2 NFP continuación
- H3 FOMC reversión en la conferencia
- H4 compresión previa al dato
- H5 absorción en GC, condicionada a datos
- A/B/C/D incremental

## 6. Preregistro
- `PREREGISTRO_H1_H5.md` versión 1, congelado con **SHA-256 `343eeb10a5cbd23e38105de5f0401379c602cdd7cd1becd50c77e0ae9167736d`**.
- El hash está anotado en `REGISTRO_PREREGISTROS.txt`, que solo se agranda, nunca se borra.
- Cualquier cambio crea una versión nueva y se informa como desvío.

## 7. Poder estadístico
Efecto mínimo detectable (80 % de poder, prueba bilateral) en unidades de desvío por evento. Como el desvío por operación es ≈ 1R, eso equivale aproximadamente a R:

| N eventos | α = 0,05 | α = 0,01 (Holm, 5 hipótesis) | Ejemplo |
|---|---|---|---|
| 40 | 0,44R | 0,54R | FOMC 2018–22 |
| 60 | 0,36R | 0,44R | CPI o NFP 2018–22 |
| 100 | 0,28R | 0,34R | CPI y NFP filtrados, más 2023–24 |
| 160 | 0,22R | 0,27R | CPI + NFP + PPI + ventas minoristas |

**Conclusión honesta:** con noticias solo se puede detectar un efecto **grande** (≥ 0,3–0,5R por evento). El umbral para que valga la pena es +0,05R, y ese efecto chico **no se puede confirmar** con 5 años de eventos.
- Las noticias valen la pena solo si el efecto real es grande, que es justamente lo que dice parte de la literatura de anuncios macro.
- Si el resultado es "positivo pero no significativo", **no se aprueba**.
- Con ~12 eventos de CPI o NFP por año, una ventaja de noticias aporta pocas operaciones por prueba de fondeo. Habría que combinarla con días sin noticias (operación mínima) o con varias familias de eventos.

## 8. Presupuesto de investigación
| Rubro | Costo | Estado |
|---|---|---|
| Calendarios BLS / Fed / BEA, ALFRED | 0 | Libre |
| Forex Factory vía proveedor de datos | Créditos del conector (centavos por consulta) | Usado: 1 consulta de prueba |
| Control del consenso con Wayback/prensa | 0 | Pendiente |
| M1 del oro 2018–22 (Dukascopy) | 0, lento | Pendiente |
| Databento GC trades 2018–22 | **A cotizar**, probablemente dentro del crédito de 125 USD o cerca | **Requiere autorización** y una cuenta/clave del usuario |
| Forward test en demo | 0 | Después de aprobar algo |
| Prueba FundedNext 25k | 199,99 USD (reembolsable con el primer pago) + EA Add-On (precio a confirmar) | Solo si hay ventaja aprobada |

Orden propuesto, sin gastar:
1. control del consenso de FF;
2. M1 del oro 2018–22;
3. H3 (FOMC, solo fuentes oficiales);
4. H1, H2 y H4 si FF pasa el control;
5. cotizar Databento solo si alguna de H1–H4 da una señal o si el usuario decide financiar H5 de todas formas.
