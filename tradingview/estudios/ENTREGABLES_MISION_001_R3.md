# Misión 001 — Ronda 3: auditorías (Decisiones 1 a 5)

Fecha: 2026-12-05. Riesgo fijo 1 %. **No se cargó ningún precio 2018–2022.** Preregistro v1 intacto (sha256 343eeb10…167736d, verificado). Nada comprado, nada ejecutado.

---
## D1 — Auditoría del simulador

### (a) Slippage medido (`auditoria_slippage.py` → `resultado_auditoria_slippage.txt`)
M1 de FundedNext 2024–26, entradas mecánicas sin señal, stops fijos, ~205.000 stops tocados en 5 activos.
- Con velas de 1 minuto solo se ve el slippage **por hueco** (el minuto abre más allá del stop). El slippage de ejecución dentro del minuto **no se ve**: para eso hace falta el historial real de órdenes de la cuenta.
- Fuera de noticias: hueco en 0,1–1,1 % de los stops, costo medio ≤ 0,002R. **Casi nulo.**
- En el minuto de noticia (08:30/08:31, 14:00/14:01): oro stop 12 → hueco en 2,5 % de los stops, media 0,044R, p99 1,73R, **máx 4,3R**; oro stop 3 → máx 6,6R; NDX stop 25 → 2,1 %, p99 0,62R.
- Conclusión: el supuesto de v1 (|N(0;0,1R)| en cada pérdida, media 0,08R) **sobreestima** el slippage común y **subestima** la cola rara de las noticias. La forma real es "casi siempre 0, a veces un salto grande".

### (b) Escenarios de dependencia y de cola (`simulador_fondeo_v2.py` → `resultado_simulador_fondeo_v2.txt`)
10.000 trayectorias por fila. El acierto se compensa para que la expectativa NETA sea la misma en todos los escenarios (así se aísla la forma). Extracto, expectativa neta +0,05R:

| perfil | base S0+D0 | slippage v1 S1 | cola normal S2 | cola de noticia oro S3 | 3/día correlacionadas D1 | rachas D2 | S3+D2 |
|---|---|---|---|---|---|---|---|
| +0,5/−1 | 83,0 % | 81,2 % | 82,9 % | **72,5 %** (12,9 % rompe la diaria) | **69,7 %** | 73,9 % | 68,0 % |
| +1/−1 | 62,2 % | 61,1 % | 62,7 % | **56,8 %** (12,4 % diaria) | **52,7 %** | 57,3 % | 54,2 % |
| +2/−1 | 47,7 % | 46,8 % | 47,0 % | 44,5 % (9,6 % diaria) | 42,5 % | 46,0 % | 45,2 % |

Con +0,03R: 67,7 / 52,2 / 42,0 % de base; peor escenario 56,2 / 45,5 / 38,7 %.

Lectura honesta:
1. **El hallazgo nuevo e importante es S3:** con riesgo 1 %, un salto de ≥ 4R en el stop rompe la pérdida diaria de 5 % **en una sola operación**. En estrategias que operan en el minuto de noticia, 10–15 % de las evaluaciones mueren así aunque la expectativa sea igual. Afecta directamente a H1, H2 (stop dentro del rango de 08:30–08:34) y en menor medida a H3 (entrada 14:30, ya pasado el minuto del comunicado). No se toca el riesgo (orden de JARVIS); se informa como costo de la familia "noticias".
2. Correlación dentro del día (3 operaciones que ganan o pierden juntas) cuesta 9–13 puntos: **operar 3 veces el mismo día no es 3 apuestas independientes**. Con 1 operación por evento (H1–H3) esto no aplica.
3. Rachas (régimen persistente ±8 pts de acierto) cuestan 0–9 puntos.
4. El slippage medio de v1 (S1) casi no cambia nada: el problema no es la media, es la cola.

### (c) Qué significa el "DD p95 14–17 %"
- Es la **caída máxima desde un pico** (el pico se reinicia en cada fase, la caída se arrastra entre las dos fases), percentil 95, **incluyendo las trayectorias que fallan**. No es una regla de FundedNext.
- La regla del 10 % mide otra cosa: el equity contra el **saldo inicial**, no contra el pico. Se puede caer 15 % desde un pico de +7 % y seguir vivo (queda en −8 %).
- Solo entre las que **pasan**: p95 ≈ 12–13 %.
- El "piso p5" (peor equity contra el saldo inicial, todas las trayectorias) da ≈ −10,6 a −11 %: lo dominan las que fallan (por definición tocan −10 %), por eso no informa mucho más.

### (d) Regla diaria: saldo vs. equity
Verificado en help.fundednext.com: límite = 5 % del saldo inicial, contando pérdidas **cerradas y flotantes**, medido desde el saldo/equity al inicio del día (ejemplo oficial: arranca el día en 110.000, pierde 5.000 → infracción). Como H1–H3 nunca dejan posiciones abiertas de un día a otro, saldo y equity al inicio del día coinciden; el simulador usa "≥ 5 %" (FundedNext infringe al pasar 5 %): conservador y de efecto despreciable.

### (e) Hora de reinicio y pérdida flotante
Reinicio 00:00 hora del servidor (GMT+2 / GMT+3 en verano) ≈ 17:00 NY. Nuestro export M1 implica servidor = NY+6 antes del 2024-07-07 y NY+7 después (ya corregido en la conversión). H1/H2 cierran 10:30 y H3 15:55 NY: **ninguna operación cruza el reinicio.** La pérdida flotante de la operación abierta cuenta para la diaria; el chequeo previo del simulador ya la cubre con el peor caso (1R + costo + 0,5R de colchón), salvo saltos, que es justamente lo que mide S3.

### Pedido al usuario (opcional, solo lectura)
Exportar desde MT5 el **historial de órdenes** de la demo (Historial → clic derecho → Informe, o "Órdenes" en CSV/HTML). Con precio pedido vs. precio ejecutado se mide el slippage real de ejecución que M1 no muestra.

---
## D2 — Auditoría del consenso de Forex Factory (30 eventos)

Muestra estratificada: 2018: 7 · 2019: 5 · 2020: 6 · 2021: 6 · 2022: 6; 15 NFP y 15 CPI m/m. Fuente: snapshots del Wayback Machine tomados **antes** del dato (columna "actual" vacía en los 30), comparados con el valor que FF muestra hoy (proveedor `forexfactory-com`). Datos en `auditoria_consenso/`.

| # | evento | fecha dato | snapshot Wayback (UTC) | horas antes | pronóstico archivado | pronóstico actual FF | ¿igual? | chequeo día del dato | estado |
|---|---|---|---|---|---|---|---|---|---|
| 1 | NFP | 2018-02-02 | 20180201061346 | 31 | 181K | 181K | sí | — | consistente |
| 2 | CPI | 2018-02-14 | 20180212184525 | 43 | 0.3% | 0.3% | sí | — | consistente |
| 3 | CPI | 2018-03-13 | 20180312152140 | 21 | 0.2% | 0.2% | sí | — | consistente |
| 4 | CPI | 2018-05-10 | 20180509213509 | 15 | 0.3% | 0.3% | sí | — | consistente |
| 5 | NFP | 2018-06-01 | 20180531090935 | 27 | 189K | 189K | sí | — | consistente |
| 6 | CPI | 2018-06-12 | 20180612001155 | 12 | 0.2% | 0.2% | sí | — | consistente |
| 7 | NFP | 2018-09-07 | 20180905200357 | 40 | 193K | 191K | no | coincide con actual | consistente |
| 8 | NFP | 2019-04-05 | 20190401222329 | 86 | 175K | 172K | no | — | no verificable |
| 9 | CPI | 2019-06-12 | 20190610141430 | 46 | 0.1% | 0.1% | sí | — | consistente |
| 10 | NFP | 2019-07-05 | 20190705120738 | 0 | 162K | 162K | sí | — | consistente |
| 11 | CPI | 2019-09-12 | 20190909005808 | 84 | 0.1% | 0.1% | sí | — | consistente |
| 12 | NFP | 2019-12-06 | 20191204035349 | 58 | 186K | 181K | no | — | no verificable |
| 13 | NFP | 2020-05-08 | 20200506160317 | 44 | -21400K | -22000K | no | coincide con actual | consistente |
| 14 | CPI | 2020-05-12 | 20200511213602 | 15 | -0.7% | -0.7% | sí | — | consistente |
| 15 | NFP | 2020-06-05 | 20200604115245 | 25 | -8000K | -7750K | no | — | no verificable |
| 16 | CPI | 2020-07-14 | 20200713121401 | 24 | 0.6% | 0.5% | no | coincide con actual | consistente |
| 17 | NFP | 2020-10-02 | 20200930004148 | 60 | 900K | 900K | sí | — | consistente |
| 18 | CPI | 2020-11-12 | 20201110104509 | 51 | 0.2% | 0.1% | no | coincide con actual | consistente |
| 19 | NFP | 2021-02-05 | 20210203120109 | 49 | 62K | 85K | no | coincide con actual | consistente |
| 20 | CPI | 2021-03-10 | 20210308131627 | 48 | 0.4% | 0.4% | sí | — | consistente |
| 21 | NFP | 2021-06-04 | 20210602023007 | 58 | 645K | 645K | sí | — | consistente |
| 22 | CPI | 2021-07-13 | 20210712042049 | 32 | 0.5% | 0.5% | sí | — | consistente |
| 23 | NFP | 2021-10-08 | 20211006190620 | 41 | 490K | 490K | sí | — | consistente |
| 24 | CPI | 2021-11-10 | 20211108015521 | 60 | 0.5% | 0.6% | no | coincide con actual | consistente |
| 25 | NFP | 2022-02-04 | 20220202021222 | 59 | 145K | 110K | no | coincide con actual | consistente |
| 26 | CPI | 2022-03-10 | 20220308042638 | 57 | 0.8% | 0.8% | sí | — | consistente |
| 27 | NFP | 2022-06-03 | 20220601135517 | 47 | 325K | 325K | sí | — | consistente |
| 28 | CPI | 2022-07-13 | 20220711104023 | 50 | 1.1% | 1.1% | sí | — | consistente |
| 29 | NFP | 2022-10-07 | 20221005161556 | 44 | 265K | 248K | no | coincide con actual | consistente |
| 30 | CPI | 2022-11-10 | 20221108043049 | 57 | 0.6% | 0.6% | sí | — | consistente |

### Resultados
- **Primer snapshot (1–3 días antes) = valor actual de FF: 19/30.** Los 11 que no coinciden se explican porque FF actualiza el pronóstico durante la semana.
- **Snapshot del mismo día del dato, antes de 08:30: 8/8 coinciden con el valor actual de FF** (incluye 6 de los 11 desacuerdos).
- Total: **27/30 consistentes** con "el valor guardado = pronóstico vigente al momento del dato", **3 no verificables** (sin snapshot del día: NFP 2019-04-05, 2019-12-06, 2020-06-05), **0 contradicciones**.
- Fechas: las 30 coinciden con el calendario oficial BLS. Hora: las 30 a 8:30 ET en el snapshot.
- Unidades: K (miles) para NFP y % para CPI; "previous" y revisiones son campos aparte.

### Problemas encontrados (y cómo quedan tratados en la Aclaración 1)
1. **El "actual" no siempre es la primera publicación:** NFP mayo 2020 se publicó −20.500K y hoy figura −20.537K. → Se usa la primera publicación cuando esté documentada.
2. **Errores de horario en FF:** CPI y/y 2021-03-10 y 2022-03-10 figuran a las 12:30Z (semana de cambio de horario). El CPI m/m tiene la hora correcta. → Hora fija 08:30 NY.
3. **Impacto variable:** el CPI m/m figuraba como impacto "medio" en 2020. → Nunca filtrar por impacto.
4. Muestra 2019 con solo 2 CPI (desbalance menor).
5. **No hecho:** comparación independiente con el consenso de Bloomberg/Reuters (no hay acceso). El pronóstico de FF es un consenso propio de FF, no necesariamente igual al de Bloomberg.

### Veredicto propuesto
**Utilizable con limitaciones** para H1, H2 y H4: el pronóstico de FF es point-in-time al momento del dato (27/27 verificables, 0 contradicciones). Limitaciones declaradas: consenso propio de FF (no Bloomberg), 10 % de la muestra sin verificar, actuales corregidos a veces. Si JARVIS exige consenso Bloomberg/Reuters, H1/H2/H4 quedan **no testeables** con esta fuente.

---
## D3 — Auditoría de H3 (FOMC)

Fuente: calendario oficial de la Reserva Federal (fomchistorical2018–2020, fomccalendars 2021–2022). Tabla completa: `auditoria_h3/fomc_2018_2022.csv`.
- **39 reuniones programadas**; comunicado a las **14:00 ET** en todas (verificado p. ej. "For release at 2:00 p.m. EDT", 2-may-2018).
- **Conferencia 14:30 ET** después de cada reunión desde enero 2019; en 2018 solo marzo, junio, septiembre y diciembre → **35 con conferencia, 4 sin**.
- No programadas (excluidas, lista cerrada): 2019-10-11, 2020-03-03 (comunicado a la mañana), 2020-03-15 (domingo), notaciones 2020-03-19/23/31 y 2020-08-27. Reunión 17–18 marzo 2020 cancelada.
- Diferencias entre reuniones (se informan, no se filtran): 19 con proyecciones (SEP); dos en jueves (2018-11-08, 2020-11-05); el régimen COVID 2020; reuniones con cambio de tasa (2018 ×4 subas, 2019 ×3 bajas, 2022 ×7 subas).
- **Ambigüedad del preregistro resuelta antes de ver precios:** la v1 dice "durante la conferencia" pero no excluye las 4 reuniones sin conferencia. → **Principal: las 39 (regla literal)**; sensibilidad con 35, informada pero no usada para aprobar. Quedó escrito en `PREREGISTRO_H1_H5_ACLARACION_1.md` con su propio sha256 en `REGISTRO_PREREGISTROS.txt`. La v1 no se tocó.
- **Potencia (honesto):** con N = 39, el efecto mínimo detectable a α = 0,05 bilateral y 80 % de potencia es ≈ 2,8/√39 ≈ **0,45R por operación**. H3 solo puede detectar un efecto muy grande; un resultado nulo no descarta una ventaja chica.

---
## D4 — Datos M1 de XAUUSD 2018–2022 (sin compras)

Nada de esto se descargó todavía: el proxy de este entorno bloquea dukascopy.com y web.archive.org (pedido de habilitación rechazado). Costos marcados "a confirmar" no fueron verificados en la web en esta ronda.

| fuente | costo | cobertura | timestamps | bid/ask y spread | riesgos | compatibilidad |
|---|---|---|---|---|---|---|
| **Dukascopy** (ticks, vía su web o Tickstory/dukascopy-node) | gratis | XAUUSD desde ~2003 | UTC, milisegundo | **bid y ask por tick** → spread real | huecos en descargas, feed de un solo banco suizo, spreads distintos a FundedNext | **mejor opción** para H1–H4: permite spread real del minuto de entrada |
| **HistData.com** | gratis | XAUUSD M1 desde ~2009 | **EST fijo sin horario de verano** (hay que convertir) | solo bid, sin spread | huecos y minutos faltantes conocidos | sirve como **segunda fuente de control**, no como principal |
| **Otro bróker MT5** (cuenta demo, exportar M1) | gratis | depende del bróker; muchos solo guardan unos años | hora del servidor (hay que deducir el desfase) | spread por vela (no por tick) | historial corto o reconstruido | opción si alguno tiene M1 desde 2018 |
| **FundedNext MT5** (el que ya tenemos) | gratis | solo **2024–26** | NY+6 / NY+7 | spread por vela | no cubre 2018–22 | **sirve para calibrar**: comparar Dukascopy vs. FundedNext en 2024 (control de calidad, no prueba de hipótesis) |
| FirstRate Data / Kibot / Polygon | pago (a confirmar) | variable | variable | variable | costo | solo si las gratuitas fallan la auditoría |

**Plan de auditoría propuesto (antes de usar para hipótesis):** 1) bajar Dukascopy M1 bid+ask 2018–2022 y HistData M1; 2) contar minutos faltantes y duplicados por día en las ventanas 07:30–10:30 y 14:00–16:00 NY de cada evento; 3) verificar el desfase horario con un evento conocido (el minuto 08:30 debe mostrar el salto); 4) comparar cierres de 1 minuto entre fuentes (diferencia mediana y p99); 5) comparar Dukascopy vs. FundedNext en 2024 para calibrar spread. No se mezclan fuentes: Dukascopy principal, HistData solo como control.
**Para avanzar necesito:** permiso para habilitar el host de Dukascopy en el entorno, o que el usuario descargue los archivos (por ejemplo con Tickstory) y los suba.

---
## D5 — Databento GC/MGC (sin compras)

- **Cotización exacta:** la API de Databento tiene una consulta de costo gratuita (`metadata.get_cost`) que da el precio exacto antes de bajar nada, pero necesita **una cuenta y una clave API del usuario**. No puedo crear la cuenta por él. Si la crea, la clave se carga por el formulario seguro del entorno (nunca por el chat) y consulto el costo sin gastar.
- **Qué datos necesita H5:** esquema `trades` (cada operación con lado del agresor) de **GC** (contrato principal, roll por volumen), CME Globex. MGC no es necesario (menos líquido; solo serviría de control).
- **Cuánto historial:** ~1 evento por día. Con α = 0,01 y 80 % de potencia, efecto mínimo ≈ 3,42/√N:
  - +0,20R → ~290 eventos ≈ **1,2 años**;
  - +0,10R → ~1.170 eventos ≈ **4,7 años**.
- **Presupuesto mínimo viable:** GC `trades` **2021–2022** (2 años, ~500 eventos, detecta ≈ +0,15R) como primera compra; ampliar a 2018–2022 solo si la primera pasa. Databento ha ofrecido créditos de prueba a cuentas nuevas (a confirmar), que podrían cubrir parte. **El precio exacto sale de get_cost; no lo invento.**
- Período de H5 = 2018–2022 (el preregistro); 2025+ sigue cerrado.

---
## Orden de ejecución (D6) y estado
1. Auditoría del simulador → **hecha** (D1).
2. Consenso FF → **hecha**, veredicto propuesto "utilizable con limitaciones" (D2). Falta la decisión de JARVIS.
3. Auditoría H3 → **hecha** (D3), aclaración registrada con hash.
4. Auditoría de datos M1 → **plan listo**, bloqueado por acceso a Dukascopy (D4).
5. Investigación H3 → espera datos M1 auditados.
6. H1, H2, H4 → esperan veredicto de D2 y datos M1.
7. H5 → espera cuenta Databento, cotización y autorización.
