# Aclaración 4 al preregistro H1–H5 (no reemplaza a la versión 1 ni a las aclaraciones 1, 2 y 3)

Fecha: 2026-12-06. Motivo: decisiones de JARVIS en la ronda 6 de D6.
**Escrita antes de calcular cualquier señal, entrada o resultado de H3 o H4** con datos reales. Los scripts de H3 solo se probaron con precios sintéticos.

Quedan intactos: la versión 1 (sha256 `343eeb10…`), las aclaraciones 1, 2 y 3, el riesgo del 1 %, las reglas de entrada, stop, objetivo y horarios, la muestra 2018–2022 y el holdout 2025+ cerrado.

## A. H4: ARCHIVADA COMO NO CONFIRMATORIA

- N efectivo (aclaración 3): 50 evaluables; 7 en 2018–19 y 8 en 2020. Con menos de 10 operaciones, esos subperíodos cuentan como no positivos (aclaración 2), así que H4 no puede aprobar el criterio de la v1 sea cual sea su resultado.
- Estado: **NO TESTEABLE COMO PRUEBA DE APROBACIÓN.** Se permiten resultados descriptivos con la etiqueta EXPLORATORIO — NO CONFIRMATORIO.
- Prohibido usar sus resultados para elegir parámetros o modificar otras hipótesis.

## B. H3: costos en tres escenarios

La v1 fija "slippage de estrés en el stop: +0,10R". JARVIS pide no presentarlo como representación del slippage real de FOMC. Se informan tres escenarios, con la misma estadística:

- **A. Base:** ejecución con BID/ASK observados de Dukascopy M1. El slippage observable en M1 (minuto que abre más allá del nivel) se mide y se informa aparte. Sin estrés adicional. Componente **no observable**: slippage dentro del minuto, rechazos y recotizaciones (requiere historial de órdenes).
- **B. Estrés moderado:** +0,10R en cada salida por stop (el costo literal de la v1).
- **C. Estrés de cola:** la única distribución empírica disponible es la del simulador v2 (feed FundedNext **2024**, informe D6 2.3): 0 huecos en 301 stops (77 en la ventana de H3, 8 días FOMC). Es degenerada en 0: no mide la cola y **no es una medición específica de FOMC 2018–2022**. Se usa su cota superior al 95 % (9,4 % por día) como probabilidad de cola, con severidad fija, como valor esperado determinista:
  - C1: severidad 1R → +0,094R por salida por stop;
  - C2: severidad 4R → +0,376R por salida por stop.

**Escenario del veredicto:** B, porque es el costo que fija la v1 (que no se modifica). Se fija ahora, antes de correr. A, C1 y C2 son informativos. Nunca se cambia el escenario según el resultado. **Pendiente de confirmación de JARVIS.**

## C. Contabilidad (sin doble conteo)

- El resultado ejecutable usa ASK para abrir compras y cerrar ventas, y BID para abrir ventas y cerrar compras. El spread ya está dentro de ese resultado y **no se descuenta otra vez**.
- Se informa: R bruto a precio MID − spread − slippage observado por hueco = R ejecutable (identidad exacta, verificada en cada operación); luego comisión y estrés → R neto.
- Comisión: 0,06 USD por onza, ida y vuelta (= 6 USD por lote de 100 oz), sobre la cantidad que arriesga el 1 % (onzas = 1 % del saldo / R_usd). En R da 0,06/R_usd. Convención tomada de la v1; **no verificada** contra la tabla de FundedNext. Se informa también, como dato, el efecto de una comisión doble.

## D. Estadística de H3 (sin cambios de fondo)

- Unidad: la reunión FOMC. Principal N = 39; sensibilidad N = 35.
- Contraste unilateral; p de permutación por inversión de signo, 200 000 permutaciones, semilla 20181231. Supuestos declarados: simetría de r_neto alrededor de 0 bajo H0 e independencia entre reuniones (signos intercambiables). Con salidas acotadas la simetría es un supuesto; se informa también el t.
- Se informa el p original y la decisión con **Bonferroni conservador α = 0,01**. No es Holm completo.
- DSR (18 pruebas): complementario; no sustituye al contraste principal.

## E. Script

- `auditoria_h3/correr_h3_v2.py` reemplaza para la ejecución a `correr_h3.py` (sha256 `5a120bd3…`), que queda archivado e intacto.
- Pruebas unitarias: `auditoria_h3/test_correr_h3_v2.py` (29 pruebas con precios sintéticos).
