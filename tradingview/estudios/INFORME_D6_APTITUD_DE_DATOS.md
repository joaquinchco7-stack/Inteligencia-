# Informe D6 — aptitud de datos (Mission 001, JARVIS ronda 5)

Estado: **EN CURSO.** Las secciones 1 y 2 están cerradas. Las secciones 3 a 5 dependen de la descarga de Dukascopy.
H1–H4 siguen **BLOQUEADAS**: no se calculó ninguna señal de precio, entrada ni resultado.

## 1. Consenso Forex Factory (FF)

Fuentes:
- `auditoria_consenso/cobertura_sesgo_potencia.py` → `auditoria_consenso/resultado_cobertura_sesgo_potencia.txt`
- Datos: `auditoria_consenso/evidencia_consenso_120_eventos.csv`

### 1.1 Cobertura por año y tipo

Cada celda es VERIFICADO / DISCREPANCIA / FALTANTE.

| Año | CPI | NFP | Total | % verificado |
|---|---|---|---|---|
| 2018 | 8/0/4 | 5/3/4 | 13/3/8 | 54 % |
| 2019 | 3/0/9 | 1/2/9 | 4/2/18 | 17 % |
| 2020 | 7/1/4 | 3/5/4 | 10/6/8 | 42 % |
| 2021 | 11/0/1 | 10/2/0 | 21/2/1 | 88 % |
| 2022 | 12/0/0 | 11/1/0 | 23/1/0 | 96 % |
| **Total** | **41/1/18** | **30/13/17** | **71/14/35** | 59 % |

Los 14 eventos con DISCREPANCIA quedan fuera del análisis principal. Los 35 FALTANTES siguen faltantes: no se reconstruye ningún pronóstico.

### 1.2 Sesgo de selección

Esta comparación no usa precios. Para los excluidos, la sorpresa se calcula con el pronóstico de FF de hoy, solo para describirlos; nunca entra al análisis.

- **Tiempo: la exclusión NO es aleatoria.**
  - Excluidos por año: 2018 11, 2019 20, 2020 14, 2021 3, 2022 1.
  - 2019 queda casi vacío (4 de 24) y la muestra verificada se concentra en 2021–22, años de inflación alta.
  - Cualquier resultado hablaría sobre todo de ese régimen.
- **Tipo:** se excluyen más NFP que CPI (30 de 60 contra 19 de 60). Fisher p = 0,063.
- **Tamaño de la sorpresa:**
  - CPI: sin diferencia. El 68 % supera el umbral en ambos grupos; Mann-Whitney p = 0,19.
  - NFP: los verificados tienen sorpresas algo mayores. Mediana 86K contra 62K; superan el umbral el 77 % contra el 57 %. Mann-Whitney p = 0,055, Fisher p = 0,17.
  - No es significativo, pero se declara como sesgo posible.

### 1.3 Comparabilidad FF – ALFRED

| Serie | FF | ALFRED (vintage del día del dato) |
|---|---|---|
| CPI | "CPI m/m": IPC-U, todos los ítems, desestacionalizado, variación mensual redondeada a 0,1 | CPIAUCSL: el mismo índice. La variación se calcula entre dos meses del mismo vintage y se redondea a 0,1 |
| NFP | "Non-Farm Employment Change": nóminas no agrícolas totales, desestacionalizadas, cambio mensual en miles | PAYEMS: el mismo nivel; cambio = nivel(t) − nivel(t−1) del mismo vintage |

- **Coincidencia empírica: 117 de 120 exactas.**
  - 2 difieren solo en formato: "0,0 %" contra "−0,0 %".
  - 1 es una diferencia real: NFP 2020-05-08, −20.500K en la primera publicación contra −20.537K en FF. Ese evento ya está excluido por DISCREPANCIA.
- **Riesgo de redondeo:** en 7 CPI la variación sin redondear queda a menos de 0,005 pp de un borde de redondeo; 6 de ellos son VERIFICADOS. Se usa el valor publicado, igual que FF.

### 1.4 N efectivo y potencia

Cuenta solo eventos VERIFICADOS con |sorpresa| ≥ el umbral de la v1. No usa precios.

| Hipótesis | N con señal | 2018–19 | 2020 | 2021–22 | MDE 80 % (α=0,01) | Potencia para +0,05R / +0,10R / +0,20R |
|---|---|---|---|---|---|---|
| H1 (CPI) | 28 | 5 | 6 | 17 | 0,60R | 2 % / 4 % / 10 % |
| H2 (NFP) | 23 | 2 | 2 | 19 | 0,66R | 2 % / 3 % / 9 % |
| H3 (FOMC) | 39* | — | — | — | 0,51R | 2 % / 4 % / 14 % |

\* Pendiente de la cobertura de Dukascopy.

- **Supuestos del cálculo:** σ = 1,0R por operación (supuesto, no medido), aproximación normal, una cola. α = 0,01 es el escalón más exigente de Holm con 5 hipótesis.
- **Hallazgo crítico — H1 y H2 no pueden aprobar el criterio de la v1, sea cual sea su resultado.**
  - El criterio exige ser positiva en ≥ 2 de 3 subperíodos.
  - Por la aclaración 2, un subperíodo con menos de 10 operaciones cuenta como no positivo.
  - H1 tiene 5 y 6 operaciones en 2018–19 y 2020; H2 tiene 2 y 2. Solo les queda 2021–22.
  - Correrlas igual solo serviría como análisis descriptivo, no para aprobar.
- **H4: referencia de 20 eventos anteriores válidos.**
  - (a) Si "válido" significa "con datos de precio": 44 eventos con señal (CPI 23, NFP 21), todos de 2020–22, porque no hay datos anteriores a 2018.
  - (b) Si significa "VERIFICADO": 25 eventos (CPI 17, NFP 8), solo de 2021–22.
  - El contraste "con compresión" contra "sin compresión" necesita una diferencia de alrededor de 1,0R (N = 40) para detectarse con 80 % de potencia.
  - Bajar 2016–17 de Dukascopy, solo como referencia del rango previo, recuperaría eventos de 2018–19 en la lectura (a). **Lo decide JARVIS.**
- **Lectura:** solo un efecto muy grande sería detectable.
  - Un borde real de +0,05–0,10R tendría menos de 5 % de potencia.
  - Un resultado no significativo no prueba que no haya borde.
  - Uno significativo con N chico probablemente esté inflado (maldición del ganador).

## 2. Simulador v2 (referencia vigente: solo 2024)

Fuentes: `auditoria_simulador_v2.py`, `auditoria_simulador_v2_paquete.py` → `resultado_auditoria_simulador_v2_paquete.txt`.

**Versión anterior archivada:** `archivo/ronda3_no_valido_para_calibracion/`, con su `LEEME.md`. Usaba 2024–26; 2025+ es período cerrado. Sus conclusiones (S3, "10–15 % de evaluaciones mueren por un salto") **no se reutilizan**.

### 2.1 Hashes (sha256)

| Elemento | Hash |
|---|---|
| `auditoria_simulador_v2.py` | `21f1049e8ca1947842ccb2695de78245803f430a81cf839ab410fd4333020538` |
| `simulador_fondeo_v2.py` | `97f18738647fe7eb64b14ef8e999f02c9f6d33d109488c2c418ef5fc1dc438d5` |
| `fabrica4_m1.py` (cargador) | `22c5782b233d4f98a9161bc3d64ccc8f7833b7bc60a0762a305988625099c299` |
| `XAUUSD.zip` (export MT5 FundedNext M1, completo) | `23d795cf7ab379b03bfc7f9e008b293e172973e8a5b6dfb85544911685712305` |
| Subconjunto 2024 tal como lo lee el script (258 días) | `4b8c3cef1f13991ed4e731b847ddd1ab4e333c5a999d21bebef732382267820b` |

### 2.2 Parámetros y supuestos

- **Días:** 24 de CPI/NFP de 2024 y 8 de FOMC.
- **Entradas mecánicas, sin señal:** compra y venta, con stops fijos de 2, 3, 4, 6, 8, 12, 16 y 20 USD.
- **Ventanas de exposición:** H1/H2 de 08:35 a 10:30 NY; H3 de 14:30 a 15:55 NY.
- **Activación del stop:** el de compra se activa por el BID; el de venta, por el ASK (máximo + spread).
- **Hueco:** si el minuto abre más allá del stop, se ejecuta a la apertura.
- **Denominador:** stops activados.
- **Spread de entrada:** se informa aparte, sin sumarlo dos veces.
- **Simulador:**
  - riesgo 1 %, pérdida diaria máxima 5 %, pérdida máxima 10 %;
  - metas 8 % y 5 %, mínimo de 5 días;
  - costo 0,02R por operación, 1 operación por evento;
  - 10.000 trayectorias con semilla 1.
- **Reloj:** el cargador supone servidor = NY+6 hasta el 2024-07-07 y NY+7 después. Se verifica en la sección 4.

### 2.3 Distribución del slippage y extremos

| Ventana | Stops activados | Días | Con hueco | Media | p99 | Máx |
|---|---|---|---|---|---|---|
| H1/H2 | 224 | 24 | 0 (0 %) | 0R | 0R | 0R |
| H3 | 77 | 8 | 0 (0 %) | 0R | 0R | 0R |

- Cero eventos por encima de 0R, 0,1R, 0,5R, 1R, 2R o 4R.
- **Cotas superiores al 95 % con cero observados:**
  - 1,0 % por stop, si los stops fueran independientes;
  - **9,4 % por día**, que es la cota relevante, porque los stops de un mismo día no son independientes.
- **Spread de entrada (es costo, no slippage):**
  - H1/H2: mediana 0,150 USD, máximo 0,240;
  - H3: mediana 0,185 USD, máximo 0,240.
- **Reloj:** el minuto de mayor rango coincide con el minuto del dato en 31 de 32 días; el restante está desfasado 2 minutos.

### 2.4 Error de calibración

1. **Muestreo:** el bootstrap por día da un intervalo degenerado en 0, porque no hubo ningún hueco. El bootstrap no puede medir una cola que no apareció en la muestra.
2. **Modelo contra lo medido:**
   - S1 supone una media de 0,080R y lo medido es 0: S1 sobreestima.
   - S3 supone 2,5 % de saltos y lo medido es 0 %, pero con 32 días no se pueden descartar frecuencias de hasta 1 % por stop ni de hasta 9 % por día.
3. **Resolución:** M1 no ve el slippage dentro del minuto, así que el 0 es una cota inferior. Para el valor real hace falta el historial de órdenes de la cuenta: precio pedido contra precio ejecutado.
4. **Monte Carlo:** el error estándar es de 0,5 pp por probabilidad. Las diferencias de menos de 1 pp no son señal.
5. **Reloj:** el desfase del cargador es un supuesto y se verifica en la sección 4.

### 2.5 Probabilidades (B y C): informativas, no son evidencia de ventaja (A)

Las expectativas de +0,03R y +0,05R son **supuestos**: ninguna hipótesis se corrió.

| Expectativa neta supuesta | Perfil | Aprueba (S0) | Aprueba (cola 2024) | Rompe pérdida máxima (cola 2024) | Rompe pérdida diaria |
|---|---|---|---|---|---|
| +0,03R | +0,5/−1 | 67,7 % | 68,4 % | 31,6 % | 0 % |
| +0,03R | +1/−1 | 52,2 % | 52,1 % | 47,9 % | 0 % |
| +0,03R | +2/−1 | 42,0 % | 42,5 % | 57,5 % | 0 % |
| +0,05R | +0,5/−1 | 83,0 % | 83,2 % | 16,8 % | 0 % |
| +0,05R | +1/−1 | 62,2 % | 62,6 % | 37,4 % | 0 % |
| +0,05R | +2/−1 | 47,7 % | 47,4 % | 52,6 % | 0 % |

### 2.6 Limitaciones conocidas

- Solo 32 días.
- No hay ningún hueco observado, así que no hay estimación de la cola.
- M1 no ve el slippage de ejecución dentro del minuto.
- σ, la expectativa y el perfil del simulador son supuestos.
- El reloj del cargador está pendiente de verificación.
- 2024 es período de verificación secundaria, ya contaminado.

<!-- SECCIONES 3-5: pendientes de la descarga -->
