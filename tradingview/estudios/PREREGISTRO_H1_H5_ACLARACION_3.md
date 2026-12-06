# Aclaración 3 al preregistro H1–H5 (no reemplaza a la versión 1 ni a las aclaraciones 1 y 2)

Fecha: 2026-12-06. Motivo: decisiones de JARVIS sobre la ronda 5 de D6 (puntos A a F).

**Escrita antes de calcular cualquier señal, entrada o resultado de H1–H4.** No se calculó ningún rango 07:30–08:29 de ningún evento. Los precios de 2016–17 todavía se están bajando y no se leyeron.

Quedan intactos:
- la versión 1 (`PREREGISTRO_H1_H5.md`, sha256 `343eeb10…167736d`): umbrales, señales, stops, objetivos, horarios, criterio de aprobación, Holm–Bonferroni sobre 5 hipótesis, período 2018–2022, holdout 2025+ y riesgo del 1 %;
- la aclaración 1 (sha256 `e1dfd539…f41b`);
- la aclaración 2 (sha256 `ab5400fd…`).

## A. H4: qué es un evento válido

H4 tiene dos tipos de eventos, y cada uno tiene requisitos distintos.

**A.1 Evento de referencia** (uno de los 20 eventos anteriores con los que se calcula la mediana del rango). Es válido si cumple todo esto:
1. Es un CPI o un NFP con fecha de publicación tomada de un calendario oficial:
   - 2018–2022: `auditoria_m1/eventos/eventos_cpi_nfp_2018_2022.csv`;
   - 2016–2017: `auditoria_m1/eventos/eventos_referencia_h4_2016_2017.csv`, con fechas de publicación de FRED/ALFRED (vintage dates de CPIAUCSL y PAYEMS). Se excluye 2017-02-13, que es una revisión de factores estacionales del CPI y no una publicación.
2. La hora oficial es 08:30 ET (BLS).
3. El archivo M1 BID de Dukascopy existe y los 60 minutos de 07:30 a 08:29 NY tienen operaciones reales. Ninguno puede estar ausente ni ser de relleno (volumen 0 y precio plano). No se interpola nada ni se completa con otra fuente.
4. **No se le exige consenso VERIFICADO**, porque la referencia solo usa precio.

**A.2 Evento evaluado** (aquel sobre el que se mide si hay compresión y se registra la operación de H4). Es válido si cumple todo esto:
1. Pertenece a 2018–2022.
2. Cumple A.1, puntos 1 a 3.
3. Su ventana crítica de H4 (07:30–08:36 NY) está COMPLETA o INCOMPLETA en BID y en ASK, según `cobertura_detallada.py`. No puede estar DESCARTADA.
4. Tiene 20 eventos de referencia válidos del mismo tipo, todos anteriores a su fecha. Él mismo nunca forma parte de su referencia.
5. **El pronóstico de FF está VERIFICADO y la sorpresa supera el umbral de H1/H2.**
   - La v1 de H4 usa la sorpresa dos veces: en la condición ("compresión **y** |sorpresa| sobre el umbral") y para elegir la dirección de la entrada.
   - Por eso la aclaración 2 ("análisis principal de H1, H2 y H4: solo VERIFICADOS") sigue vigente para el evento evaluado.
   - La decisión de JARVIS de no exigir VERIFICADO se aplica a los eventos de referencia (A.1), que no usan la sorpresa. **Pendiente de confirmación por JARVIS.**

**A.3 Medida y regla:**
- Rango previo = máximo de los HIGH del BID − mínimo de los LOW del BID, en los 60 minutos de 07:30 a 08:29 NY de Dukascopy.
- Es la misma medida para los eventos de referencia y para los evaluados.
- Se usa el BID porque es el único lado que se baja de 2016–17. Así la referencia y el evento evaluado se miden con la misma serie.
- La referencia de un evento es la mediana de los rangos de los **20 eventos válidos más recientes del mismo tipo** (CPI con CPI, NFP con NFP), anteriores a su fecha.
- Si un evento de referencia no es válido, se saltea y se sigue hacia atrás.
- Si no se llega a 20, el evento evaluado queda **NO EVALUABLE**. Nunca se reduce el lookback de 20.
- Compresión = rango del evento menor que esa mediana (desigualdad estricta, como en la v1).

**A.4 Contraste:**
- Los dos grupos (con compresión y sin compresión) son eventos evaluados válidos según A.2. Los dos cumplen la condición de sorpresa y se operan con la misma regla de la v1.
- El N efectivo se informa después de aplicar todos los requisitos: por tipo, por año y por grupo.

## B. Dukascopy 2016–2017: solo referencia histórica

- Se usa **solo** para calcular el rango previo de los eventos de referencia de H4 (A.1).
- **Prohibido:**
  - calcular resultados, señales u operaciones de H4, o de cualquier otra hipótesis, en 2016–2017;
  - usar esos años para descubrir parámetros, elegir umbrales u optimizar variantes;
  - sumar eventos de esos años a la muestra de evaluación.
- Si un día de 2016–17 no cumple A.1 punto 3, ese evento de referencia no es válido.
  - Si por eso un evento evaluado no llega a 20 referencias válidas, queda NO EVALUABLE.
- Datos: archivos BID originales de Dukascopy. Su registro de descarga (url, bytes, sha256) queda en `registro_descarga.csv` de la carpeta de descarga.

## C. H1 y H2: ARCHIVADAS COMO NO CONFIRMATORIAS

- No pueden cumplir el criterio de subperíodos de la v1 con los eventos verificables: 5/6/17 operaciones en H1 y 2/2/18 en H2.
- Se permite un informe descriptivo separado, con la etiqueta **EXPLORATORIO — NO CONFIRMATORIO**.
- **Prohibido:**
  - presentarlas como evidencia de ventaja estadística o declararlas aprobadas;
  - elegir parámetros con sus resultados;
  - combinarlas después con otros períodos para aumentar la potencia;
  - usarlas para modificar H3 o H4.
- Se conservan los datos y los resultados descriptivos.

## D. H3: hipótesis principal de la próxima etapa (TESTEABLE CON LIMITACIONES)

1. **Regla principal literal de la v1, con N = 39** (lista oficial de `auditoria_h3/fomc_2018_2022.csv`).
2. **N = 35** (solo reuniones con conferencia, según la aclaración 1): sensibilidad separada. Nunca reemplaza al resultado principal.
3. No se seleccionan reuniones de forma retrospectiva por SEP, cambios de tasa, COVID, conferencia ni ninguna otra característica.
4. **Stop primero:** si el stop y el objetivo caen en el mismo minuto M1 y no hay ticks que resuelvan el orden, cuenta el stop.
5. **Costos:** según la v1. Spread real del minuto de entrada (ask − bid de Dukascopy), comisión de 0,06 USD y slippage de estrés de +0,10R en el stop. Se informan aparte el spread, el costo y el slippage.
6. No se modifican entradas, stops, objetivos, horarios ni riesgo.
7. Se informan **todos** los eventos, incluidos los negativos y los que no tienen operación.
8. **Potencia:** se recalcula con el N efectivo y el σ observado, y se informa junto al resultado.
9. Un resultado nulo no descarta efectos menores que el MDE (alrededor de 0,51R con σ = 1R y α = 0,01).
10. **Corrección múltiple:** se mantiene Holm sobre las 5 hipótesis de la v1. Con H1/H2 archivadas y H5 sin datos, H3 se juzga con el umbral más exigente: α = 0,05 / 5 = 0,01.
    - Archivar hipótesis no se usa para relajar la corrección.
    - Si H4 también se corre, se aplica Holm ordenando los p-valores de las hipótesis corridas, siempre con denominador 5.

## E. Condición previa para correr H3

- Hay que completar la calibración FundedNext 2024 (44 días) y emitir el informe definitivo.
- Si la calibración completa cambia las conclusiones de aptitud, se documenta el impacto antes de seguir.
- El protocolo no se modifica para mejorar la coincidencia entre feeds.

## F. Límites que no cambian

- Riesgo fijo del 1 %.
- Sin comprar datos ni servicios.
- Sin operaciones reales.
- Holdout 2025+ cerrado.
- Ningún preregistro se modifica en silencio.
- Nada se optimiza después de ver resultados.
