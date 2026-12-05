# Auditoría — Mission 001 (versión reducida)

Fecha: 2026-12-05. Autor: Claude (investigador independiente). Sin datos nuevos mirados para escribir esto.
Registro de lo ya investigado: `REGISTRO_INVESTIGACION_128M.md`. Verificación matemática: `verificar_techo_fondeo.py` → `resultado_verificar_techo_fondeo.txt`.

## 0. Corrección de un número que di antes
Dije que hacían falta **≈ +0,10R por operación** para pasar la Stellar 2-Step más de la mitad de las veces. **Es demasiado pesimista.**
Mi simulador del bot (`bot_fondeo.py`) achicaba el riesgo cerca del −10 % y cortaba la simulación en 400 operaciones, y eso bajaba las probabilidades.
Con la fórmula exacta de la ruina del jugador, confirmada por simulación (diferencia < 0,3 puntos), con riesgo **1 %**, operación 1:1 y una por día:

| Expectativa neta por operación | Acierto a 1:1 | Pasa F1 y F2 |
|---|---|---|
| 0 | 50 % | **37,0 %** (= 10/18 × 10/15) |
| +0,02R | 51 % | 46,9 % |
| **+0,03R** | **51,5 %** | **51,9 %** |
| +0,05R | 52,5 % | 61,6 % |
| +0,10R | 55 % | 81,0 % |

**La forma de la distribución importa.** Con la misma expectativa de +0,05R, riesgo 1 % y 0,02R de costo:
- ganar 0,5R / perder 1R pasa el **83 %**;
- 1:1 pasa el 62 %;
- 1:2 pasa el **47 %**;
- colas gordas (salidas por tiempo con movimientos extremos) pasa el 58 %.

Lo que manda es la **expectativa sobre la variabilidad** de cada operación, no la expectativa sola. Por eso, para una prueba con meta y límite, conviene un RR fijo ≤ 1.

**La trampa.** Una ventaja de +0,03R alcanza para estar a favor, pero **es casi imposible de demostrar con historia**:
- el desvío por operación es ~1R;
- para t = 2 hacen falta (2 / 0,03)² ≈ **4.400 operaciones**.

Ahí está el problema central de todo el proyecto.

## 1. ¿Qué sabemos después de ~128 millones de pruebas?
- Con velas (H1 y M1), en 12 mercados y con costos de FundedNext, **no hay ninguna regla de entrada técnica con ventaja ≥ 0,05R que sobreviva a datos no usados para elegirla**.
- El **manejo de la operación no crea ventaja**: break-even, parciales, RR negativo, stops grandes. Solo cambia la forma de la distribución.
- Los "acierto 80–100 %" que aparecen son errores de simulación o RR negativos que pierden en las colas.
- Lo que **no podemos afirmar**: que no exista una ventaja **chica** (+0,01 a +0,04R). Nuestras pruebas a ciegas no tienen poder para verla.
- Hay un efecto chico que se repitió: vender EURUSD/GBPUSD a las 15:00 NY, ~+0,013R (≈1 pip). Es real o persistente, pero queda por debajo del umbral útil.

## 2. Familias que ya no vale la pena investigar
Todas las de la lista final de `REGISTRO_INVESTIGACION_128M.md`, más las A, B, C y C2 de JARVIS. En particular:
- SMC/ICT en velas (barridos, BOS/CHoCH, FVG, OB) en cualquier combinación;
- rupturas de rangos de sesión;
- VWAP y perfil de volumen con volumen de ticks;
- cualquier "optimización del manejo".

## 3. Hipótesis nuevas con más fundamento (preregistrar antes de mirar)
| ID | Hipótesis | Fundamento | Datos |
|---|---|---|---|
| H1 | **Sorpresa de CPI/NFP → continuación en el oro**: la dirección de los primeros 5–15 min después del dato, cuando la sorpresa (dato − consenso) es grande, continúa en las 1–3 h siguientes | Absorción lenta de información; literatura de eventos macro | Calendario con consenso histórico + M1 oro |
| H2 | **FOMC → reversión del primer impulso** en oro/EURUSD durante la conferencia | Reacción inicial al comunicado vs. tono de la conferencia (14:30) | Fechas FOMC (públicas) + M1 |
| H3 | **Antes del dato: compresión de volatilidad** → la ruptura del rango previo al dato tiene dirección según la sorpresa | Liquidez que se retira antes del evento | Calendario + M1 |
| H4 | **Días sin noticias vs. con noticias**: las mismas reglas descartadas ¿cambian de signo según el calendario? (pocas pruebas, sin optimizar) | Régimen informativo distinto | Calendario + resultados ya calculados |
| H5 | **Order flow real en GC/MGC (oro)**: absorción (mucho volumen agresivo sin avance de precio) en extremos de sesión → reversión | Microestructura: liquidez pasiva grande | CME trades con lado del agresor |
| H6 | **Divergencia precio–CVD en barridos de liquidez** del oro | El barrido sin agresión real sería caza de stops | CME trades |
| H7 | **Relación EURUSD–GBPUSD**: desvío del diferencial intradía que se cierra (pocas variantes) | Arbitraje estadístico entre pares muy correlacionados | M1 que ya tenemos |

Para cada una: **máximo ~20–50 variantes**, criterio de rechazo escrito antes, y conteo de pruebas acumulado.

## 4. Datos que hay que conseguir
1. **Calendario económico con consenso histórico**: fecha/hora exacta, actual, consenso y previo para CPI, NFP y FOMC desde 2018.
   - Fuente: Forex Factory, al que podemos acceder desde acá (historial con actual/forecast/previo).
   - Fechas y horas FOMC: Reserva Federal, públicas.
   - Riesgo: el "consenso" de Forex Factory puede diferir del de Bloomberg. Es una limitación declarada.
2. **M1 de FundedNext más largo**: el oro desde 2021 y FX desde 2018 que dice tener JARVIS. Hay que verificar su integridad.
3. **CME** (solo si H1–H4 o el presupuesto lo justifican): operaciones con lado del agresor de GC/MGC.

## 5. Lo que podemos hacer YA con los datos actuales
- H7 con el M1 de EURUSD/GBPUSD 2024–26.
- H1–H4 apenas tengamos el calendario: es gratis, y el M1 de oro y FX 2024–26 ya está. Con 2018–22 de JARVIS sería mejor.
- Reemplazar el simulador del bot por la versión exacta, sin el sesgo pesimista.

## 6. Riesgos estadísticos
- **Poder estadístico**: los eventos son pocos (CPI y NFP ≈ 12 al año cada uno; FOMC ≈ 8). En 2018–22 hay unos 60 de cada uno. Con eso solo se pueden ver efectos **grandes** (≥ 0,3R por evento).
- **Pruebas múltiples**: cada variante cuenta. Hay que llevar un contador global y aplicar Deflated Sharpe o Bonferroni-Holm por familia.
- **Look-ahead en noticias**: usar solo el consenso publicado **antes** del dato. Hay que verificar que el horario de MT5 coincida con la hora del dato al minuto (ya vimos que FundedNext cambió de NY+6 a NY+7 el 7/7/2024).
- **Slippage en noticias**: el spread se abre mucho en el minuto del dato. Hay que usar el spread real del minuto y sumar slippage extra (p. ej. 2× spread) como prueba de estrés.
- **Holdout**: 2025 en adelante cerrado para JARVIS. El OOS 2023–24 ya está visto. **La única confirmación limpia es prospectiva.**

## 7. Arquitectura mínima
No hace falta el motor masivo. Alcanza con:
1. un **registro de hipótesis** (archivo o SQLite) con ID, fecha, especificación, criterio de rechazo y contador de pruebas;
2. un **cargador de datos M1** que ya existe (`fabrica4_m1.cargar` / `fabrica5_vwap_perfil.cargar`) con la corrección de hora del servidor;
3. un **módulo de eventos** (calendario → ventanas de tiempo);
4. el **evaluador** conservador que ya está validado;
5. el **simulador de fondeo** exacto (fórmula + Monte Carlo).

Todo lo demás (dashboard, programación genética) puede esperar a que haya algo que valga la pena mostrar.

## 8. Costo de los datos de CME
- **Databento**, el proveedor más accesible para CME:
  - USD 125 de crédito gratis al registrarse;
  - historia desde 2010;
  - cobro por uso, en USD por GB según el tipo de dato.
  - El plan mensual "Standard" incluye solo los **últimos 12 meses** de operaciones (trades/MBP-1). Para más años hace falta pago por uso o un plan superior.
- El precio exacto **no lo invento**: Databento calcula el costo de cada pedido gratis antes de bajar nada (`metadata.get_cost`). Con una clave de API puedo cotizar exacto, por ejemplo "GC trades 2021–2024", sin gastar.
- Orden de magnitud esperado: la cinta de operaciones de **un** contrato de oro (MGC o GC) por algunos años probablemente entre en el crédito gratis o lo supere por poco. El libro completo (L2/L3) es mucho más caro y **no hace falta** para delta y CVD.
- Alternativa más barata: los datos de las plataformas de futuros (Sierra Chart, NinjaTrader con un broker de futuros) suelen traer historial de ticks con lado del agresor a bajo costo, pero con menos control de calidad.

## 9. Evidencia necesaria para autorizar un forward test
Todo registrado **antes** de mirar los datos de prueba:
1. Hipótesis preregistrada, con explicación económica y conteo de variantes.
2. Tres condiciones en el período de investigación:
   - expectativa neta **≥ +0,05R** después de spread real + comisión + slippage de estrés;
   - **t ≥ 3** sobre operaciones independientes (agrupadas por día);
   - Deflated Sharpe > 0,95 con el número total de pruebas de la familia.
3. Signo positivo en **≥ 2 de 3 sub-períodos** y en **≥ 2 activos** cuando la hipótesis lo permita.
4. No depender de las 5 mejores operaciones: sacarlas y que siga positiva.
5. Simulación de fondeo (fórmula + Monte Carlo con remuestreo por bloques) con **≥ 50 %** de aprobación a riesgo 1 %.
6. Si pasa: congelar código y parámetros (hash) y hacer **forward test en demo** con un tamaño definido de antemano. Por ejemplo, 100 operaciones o 6 meses, lo que llegue primero, con una regla de corte escrita: si la expectativa del forward queda por debajo de 0, se descarta.

## Conclusión honesta
Hoy **no tenemos ninguna ventaja demostrada**. La buena noticia es que el umbral para estar a favor en la prueba es más bajo de lo que dije (≈ +0,03R, no +0,10R). La mala es que una ventaja así de chica no se puede demostrar con 3 años de M1.

Por eso las líneas que valen la pena son las que podrían tener efectos **grandes por evento**: noticias y order flow. Lo que no conviene es seguir rascando velas.
