# Informe de cierre — H3 (FOMC: reversión del primer impulso durante la conferencia)

**Estado: ARCHIVADA — NO APRUEBA — NO CONFIRMATORIA COMO VENTAJA OPERABLE.**
Decisión de JARVIS (mandato de cierre). Fecha: 2026-12-06.

**H3 no debe volver a ejecutarse, ni con otros parámetros ni con otros datos, y no debe optimizarse.** Sus resultados no se usan para elegir parámetros de ninguna estrategia nueva (ver `REGISTRO_CONTAMINACION_DATOS.md`).

## 1. Qué se probó

- **Regla (preregistro v1, literal):**
  - señal = dirección del oro (BID) entre 14:00 y 14:29 NY;
  - entrada a la apertura de 14:30, en contra;
  - stop en el extremo del rango 14:00–14:29 del lado del impulso;
  - objetivo 1R; salida forzada 15:55.
- **Muestra:** las 39 reuniones FOMC programadas de 2018–2022 (aclaración 1). No se incluyen reuniones de emergencia.
- **Unidad estadística:** la reunión. NO TRADE cuenta como 0R dentro del denominador.
- **Datos:** Dukascopy M1 BID/ASK, 78 archivos, hash combinado `cae9fbe7…`.
- **Ejecución:** BID/ASK reales del minuto; stop primero si el orden dentro del minuto es ambiguo; llenado a la apertura si el minuto abre más allá del nivel.
- **Costos:** spread incluido una sola vez por la ejecución; comisión de 0,06 USD/oz ida y vuelta; slippage de estrés según escenario.
- **Prueba:** permutación unilateral por inversión de signo (200 000 permutaciones, semilla 20181231). Bonferroni conservador α = 0,01. DSR complementario.

## 2. Trazabilidad

| Elemento | Referencia |
|---|---|
| Script ejecutado | `auditoria_h3/correr_h3_v4.py`, sha256 `aecde0e25d2f4033090d9a1512e449787c645de9f534af47fc24e4ab45e99645` |
| Commit autorizado | `ca653f3` |
| Commit de la ejecución | `fd3a3f6` |
| Ejecución | **Única**: 2026-12-06 13:48:49–13:48:50 UTC, código 0, stderr vacío |
| Controles previos | hash del script, 78 archivos contra la lista registrada, hash combinado, preregistro v1 y aclaraciones 1–4: todos OK |
| Salidas | `auditoria_h3/resultado_h3_v4/` (sin modificar; hashes en la sección 8) |

Las versiones anteriores del script (v1 `5a120bd3…`, v2 `4e4183be…`, v3 `f5117566…`) se conservan intactas y nunca se ejecutaron con datos reales.

## 3. Resultado oficial (escenario B, N = 39)

| Métrica | Valor |
|---|---|
| Expectativa neta media por reunión | **−0,2048R** |
| Desviación estándar | 1,047R |
| t | −1,22 |
| IC 95 % de la media (t, 38 gl)¹ | [−0,544R; +0,135R] |
| p unilateral por permutación | 0,883 |
| DSR (18 pruebas) | 0,001 |
| Sin las 5 mejores reuniones | −0,381R |
| MDE 80 % (α 0,01, σ observado) | ≈ 0,53R |
| Subperíodos positivos | 1 de 3 |
| Salidas | 17 por objetivo, 21 por stop, 1 por tiempo; 0 NO TRADE; 0 NO EVALUABLE |

¹ Calculado a mano a partir de la media y σ impresas por el script; el script no lo calcula.

**Criterios de aprobación v1, todos fallados:**
- media ≥ +0,05R ✗
- p < 0,01 ✗
- DSR > 0,95 ✗
- positiva en ≥ 2 de 3 subperíodos ✗
- positiva sin las 5 mejores ✗

### Subperíodos (escenario B, media por reunión)

| Subperíodo | Reuniones / operaciones | Media | Positivo |
|---|---|---|---|
| 2018–19 | 16 / 16 | −0,434R | no |
| 2020 | 7 / 7 | −0,256R | no (menos de 10 operaciones) |
| 2021–22 | 16 / 16 | +0,047R | sí |

## 4. Escenarios de slippage (N = 39)

| Escenario | Estrés medio | R neto medio | t | p perm. | Uso |
|---|---|---|---|---|---|
| A — base (sin estrés) | 0 | −0,151R | −0,94 | 0,820 | informativo |
| **B — +0,10R por stop** | 0,054R | **−0,205R** | −1,22 | 0,883 | **veredicto** |
| C1 — cola, severidad 1R | 0,051R | −0,202R | −1,21 | 0,881 | informativo |
| C2 — cola, severidad 4R | 0,203R | −0,353R | −1,86 | 0,965 | informativo |

El 9,4 % de C es una **cota convencional**: 0 de 32 días de evento de 2024 con hueco, por la regla del tres (la binomial exacta da 8,9 %). No es una probabilidad empírica validada ni específica de FOMC.

## 5. Sensibilidades (escenario B; no reemplazan al principal)

| Sensibilidad | Reuniones | Operaciones | NO TRADE | R neto medio por reunión | p perm. | Criterios |
|---|---|---|---|---|---|---|
| N = 35, reuniones **con** conferencia (aclaración 1)² | 35 | 35 | 0 | −0,278R | 0,941 | todos ✗ |
| Entrada 14:45 | 39 | 27 | 12 (stop inválido) | −0,022R | 0,571 | todos ✗ |
| Objetivo 0,5R | 39 | 39 | 0 | −0,282R | 0,981 | todos ✗ |

² **Corrección documental:** la autorización de JARVIS decía "sensibilidad sin conferencia: 35". La sensibilidad registrada y ejecutada es **con** conferencia: 35 reuniones; se excluyen 2018-01-31, 2018-05-02, 2018-08-01 y 2018-11-08. Solo se corrige la etiqueta; no cambia ningún resultado.

**Desgloses descriptivos (escenario B, no son filtros):**

| Desglose | N | R neto medio |
|---|---|---|
| con SEP | 19 | −0,196R |
| sin SEP | 20 | −0,213R |
| 2020 | 7 | −0,256R |
| jueves | 2 | −1,147R |

## 6. Descomposición de costos (media por operación, N = 39)

| Componente | R |
|---|---|
| Resultado bruto a precio MID | **+0,142** |
| − Spread (entrada + salida, contado una vez) | 0,249 |
| − Hueco observado en M1 (slippage visible) | 0,000 |
| = Resultado ejecutable | −0,108 |
| − Comisión (0,06 USD/oz) | 0,043 (0,086 si fuera el doble) |
| − Estrés B | 0,054 |
| = **Neto B** | **−0,205** |

- Spread de entrada mediano: 0,354 USD.
- R_usd mediano: 1,82 USD.

## 7. Limitaciones

1. **Datos M1:**
   - no se observa el orden dentro del minuto; se aplica stop primero, que es conservador;
   - no se observan el slippage dentro del minuto, los rechazos ni las recotizaciones; el hueco de 0 es una cota inferior;
   - no hay ticks para ninguna de las 39 reuniones.
2. **Comparabilidad con FundedNext:**
   - el spread de Dukascopy (mediana 0,35 USD en la entrada) es mayor que el que informa FundedNext en 2024 (≈ 0,15–0,21), pero la columna de spread de MT5 no se mide igual que ask − bid;
   - los niveles absolutos difieren en un desplazamiento casi constante (calibración D6, sección 4.2);
   - la comisión de 0,06 USD/oz **no está verificada** contra la tabla oficial de FundedNext;
   - por todo esto, el costo podría estar sobreestimado respecto de esa cuenta. **No se ajusta después de ver resultados.**
3. **Potencia:**
   - con N = 39 y σ ≈ 1R, solo se detectan efectos de alrededor de 0,5R o más;
   - un resultado nulo **no descarta** efectos menores (por ejemplo, +0,05–0,10R);
   - el bruto de +0,14R tampoco es significativo.
4. **Supuestos de la permutación:** simetría bajo H0 e independencia entre reuniones. Con pagos acotados en ±1R, la simetría es un supuesto.
5. **Régimen:** el único subperíodo positivo es 2021–22 (+0,05R), dentro del ruido.

## 8. Observación posterior (NO es una hipótesis ni una regla)

En la tabla de 39 reuniones, las pérdidas por spread pesan más cuando R_usd es chico. Por ejemplo, 2020-01-29: R = 0,27 USD, spread = 1,0R.
- Es una **observación posterior al resultado**, sin validar.
- **No se usa** para proponer filtros de R mínimo, horarios, entradas ni variantes de H3; hacerlo sería optimizar después de ver resultados.
- Vale solo como recordatorio general: toda hipótesis nueva tiene que definir antes de ver datos su relación entre costo y tamaño del stop.

## 9. Conclusión

- **Evidencia desfavorable** para H3 como ventaja operable con estos costos: la media neta es negativa en los cuatro escenarios y en las tres sensibilidades, y no se cumple ningún criterio.
- **Inconclusa** para efectos menores al MDE.
- Ninguna lectura de este informe es una recomendación de operar con dinero real ni de comprar una cuenta de fondeo.

## 10. Estado de la familia H1–H5 (Mission 001)

| Hipótesis | Estado |
|---|---|
| H1 (CPI) | ARCHIVADA, no confirmatoria: la muestra verificable no permite cumplir el criterio de subperíodos |
| H2 (NFP) | ARCHIVADA, no confirmatoria: mismo motivo |
| H3 (FOMC) | **EJECUTADA UNA VEZ — NO APRUEBA — ARCHIVADA** |
| H4 (compresión previa) | ARCHIVADA, no confirmatoria: 7 y 8 eventos en 2018–19 y 2020 (aclaración 4) |
| H5 (order flow) | Sin datos aprobados; no se corrió |

**Ninguna hipótesis de Mission 001 mostró una ventaja estadística.**

## 11. Hashes de los artefactos archivados

Ver `MANIFIESTO_ARCHIVO_H3.txt` (sha256 de cada artefacto, generado al cerrar).
