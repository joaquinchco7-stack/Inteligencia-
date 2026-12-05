# Aclaración 2 al preregistro H1–H5 (no reemplaza a la versión 1 ni a la aclaración 1)

Fecha: 2026-12-05. Motivo: decisiones de JARVIS en la ronda 4 sobre Forex Factory (FF) como fuente de consenso.
**Escrita antes de calcular cualquier señal, entrada o resultado de H1–H4.** Hasta ahora, de 2018–2022 solo se leyeron precios para auditar la calidad de los datos (cobertura, huecos, spread y minuto de mayor rango). No se midió ninguna sorpresa contra ningún precio.

- La versión 1 (`PREREGISTRO_H1_H5.md`, sha256 `343eeb10…167736d`) queda intacta: umbrales, señales, stops, objetivos, horarios, criterio de aprobación, Holm–Bonferroni, período y riesgo del 1 %.
- La aclaración 1 sigue vigente, salvo el punto B, que esta aclaración precisa.

## Qué cambia respecto de la aclaración 1, punto B

| Aclaración 1 | Aclaración 2 |
|---|---|
| Consenso = pronóstico de FF guardado hoy, porque la muestra de 30 eventos coincidió. | Consenso = pronóstico de FF **solo si se verificó que existía antes del dato**, con una captura de Wayback anterior a las 08:30 NY. |
| Los 3 eventos sin verificación del día se usan igual, marcados. | Los eventos sin verificación **no entran** en el análisis principal. |

## Regla de evidencia, por evento

Archivo: `auditoria_consenso/evidencia_consenso_120_eventos.csv`. Script: `auditoria_consenso/evidencia_por_evento.py`. Capturas originales: `auditoria_consenso/snapshots_wayback/`.

1. **VERIFICADO**: hay una captura anterior a las 08:30 NY del día del dato, que muestra la fila del evento con el mismo pronóstico que FF muestra hoy. Se usa ese pronóstico.
2. **DISCREPANCIA**: la última captura anterior al dato muestra un pronóstico distinto del de hoy.
   - Todas estas capturas son de 13,9 h a 92,7 h antes del dato.
   - FF actualiza el pronóstico durante la semana: ninguna de las 24 capturas tomadas a 12 h o menos del dato muestra diferencias.
   - Ejemplo: el CPI de 2020-11-12 mostraba 0,2 % el 10-nov y 0,1 % el 11-nov, igual que hoy.
   - El valor que había en el momento del dato no se puede verificar, así que el evento **queda afuera del análisis principal**.
3. **FALTANTE**: no hay ninguna captura del calendario en la semana del dato.
   - Casi todo 2019 y enero–abril de 2020 caen acá. En ese período `forexfactory.com/calendar` era la página de perfil de un usuario, y `calendar.php` casi no tiene capturas.
   - Queda afuera. No se reconstruye nada.
4. **Actual** = primera publicación (ALFRED/FRED vintage del día del dato), no el valor revisado.
   - Coincide con el actual de FF en 119 de 120 eventos. Dos casos que FF muestra como 0,0 % y ALFRED como −0,0 % se cuentan como coincidencias, porque son el mismo valor con otro formato.
   - La excepción es el NFP de 2020-05-08: −20.500K en la primera publicación y −20.537K en FF. Se usa −20.500K, aunque igual queda afuera por DISCREPANCIA.
5. Cada evento registra fuente, captura (UTC), horas antes del dato, pronóstico, primera publicación, unidad y serie.

## Resultado de la clasificación (120 eventos CPI/NFP 2018–2022)

| | CPI | NFP | Total |
|---|---|---|---|
| VERIFICADO | 41 | 30 | **71** |
| DISCREPANCIA | 1 | 13 | 14 |
| FALTANTE | 18 | 17 | 35 |

Por año:

| Año | VERIFICADO | DISCREPANCIA | FALTANTE |
|---|---|---|---|
| 2018 | 13 | 3 | 8 |
| 2019 | 4 | 2 | 18 |
| 2020 | 10 | 6 | 8 |
| 2021 | 21 | 2 | 1 |
| 2022 | 23 | 1 | 0 |

## Consecuencias que se fijan ahora, antes de ver resultados

- **Análisis principal de H1, H2 y H4: solo eventos VERIFICADOS.**
- **Sensibilidades informadas, que no se usan para aprobar:**
  - (i) los 85 eventos con captura, usando el pronóstico de la captura;
  - (ii) los 85 eventos con captura, usando el pronóstico de FF de hoy.
- **Subperíodos del criterio de aprobación (2018–19, 2020, 2021–22):**
  - 2018–19 queda con 17 eventos (13 CPI/NFP de 2018 y 4 de 2019); 2020 queda con 10.
  - "Positiva en ≥ 2 de 3 subperíodos" se aplica igual. Si un subperíodo tiene menos de 10 operaciones con señal, se informa como "sin datos suficientes" y **cuenta como no positivo**. Esto es más conservador que la v1, no menos.
- **Muestra:** con 71 eventos (41 CPI, 30 NFP), cada hipótesis tiene N < 100, así que rige la rama de la v1 "p de permutación con Holm < 0,05". Ningún umbral cambia.
- **Limitaciones que se repiten en todo informe:**
  - FF no es un consenso institucional ni equivale a Bloomberg/Reuters.
  - La muestra verificada pesa más sobre 2021–22 que sobre 2019.
  - La auditoría de 30 eventos y esta clasificación son evidencia de consistencia, no una certificación del historial completo.
- **H3 (FOMC):** no usa consenso; no cambia.

## Lo que NO cambia
Umbrales, señales, stops, objetivos, horarios de entrada y salida, criterio de aprobación, Holm–Bonferroni, período 2018–2022, holdout 2025+ cerrado y riesgo del 1 %.
