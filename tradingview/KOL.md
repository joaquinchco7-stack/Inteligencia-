# KOL · Kiss of Life (CRT) — indicador limpio

Archivo: `kol_crt.pine`. Es un indicador independiente del `crt_multi_tf.pine` y se puede usar sin el otro.

## Alineación (elegí una)
| Opción | Rango (vela anterior) | Gráfico / MPS |
|---|---|---|
| Posición | Mensual | 4H |
| Swing | Semanal | 1H |
| Daily trading | Diario | 5m |
| Scalping | 4H | 1m |

El gráfico tiene que estar en la temporalidad baja de la opción que elegiste.

## Qué marca
1. **CRH / CRL** (y el **EQ** al 50%): el máximo y el mínimo de la vela anterior de la temporalidad mayor.
2. **Barrida**: el precio pasa el CRH (setup bajista) o el CRL (setup alcista).
   - **TS**: la barrida fue solo con mecha.
   - **TBS**: un cuerpo cerró más allá del nivel barrido.
3. **MPS (Market Profile Shift)**: con el patrón 1-2-3, el punto 3 barre al 1 y el precio **cierra** más allá del **2**, que es el swing donde arrancó la pierna de la barrida.
4. **KISS**: el precio vuelve a tocar el nivel MPS.
5. **KOD (Kiss of Death)**: después del MPS, el precio barre un swing menor sin pasar el extremo de la barrida principal y cierra de vuelta adentro. Se marcan hasta 2 por setup.
6. **Objetivo**: el extremo opuesto del rango (línea discontinua).
7. **Invalidación**: un cierre más allá del extremo de la barrida. La línea queda marcada como `MPS ✗`.

Se arma un setup por cada vela de la temporalidad mayor. El panel muestra el rango, el filtro, el estado del setup, los niveles y la fila **PASO** con lo que hay que esperar.

## Filtro de dirección
- **Ninguno**: la dirección la da la barrida.
- **Estructura de la vela mayor**: solo opera a favor del último cierre de la temporalidad mayor que haya quedado fuera del rango anterior.
- **CRT confirmado (vela 3)**: solo opera si las dos velas anteriores formaron un CRT, es decir, si la vela actual es la vela 3.

## Avisos
En TradingView: Crear alerta → Condición: **KOL** → "Cualquier llamada a la función alert()". Avisa del MPS, el KISS y el KOD, con el objetivo y la invalidación.

## Filtros de confluencia (opcionales)
- **Sesgo de la TF superior**: solo opera a favor de la temporalidad superior. Para Daily trading es la semanal, para Swing la mensual y para Scalping la diaria. Se puede definir por **Estructura** o por **CRT confirmado**.
- **Descuento / prima**: las compras solo valen si el CRL barrido está por debajo del 50% (EQ) de la vela anterior de la temporalidad superior. Las ventas, solo si el CRH barrido está por encima.
- **Killzones**: la barrida tiene que pasar dentro de las ventanas horarias. Por defecto son Londres 02:00–05:00 y Nueva York 07:00–11:00, hora de NY, y se pueden editar.

---

# CRT · Alineación HTF + Cascada (M · W · D · H4)
Archivo: `crt_alineacion_htf.pine`.

- **Estado de cada temporalidad** (M, W, D y H4):
  - **CRT confirmado**: activo durante la vela 3, hasta que el precio toca el objetivo o se invalida.
  - **En formación**: la vela actual barrió un extremo de la anterior y el precio volvió adentro.
  - **Zona**: indica si el precio está en prima o en descuento.
- **Cascada**: cuando una temporalidad mayor confirma un CRT, el indicador espera a que la temporalidad de abajo confirme un CRT en la misma dirección **después** del de la mayor.
  - Mensual → Semanal
  - Mensual → Diario
  - Semanal → Diario
  - Diario → H4
  - H4 → H1
  - Diario → H1
  - **Triple**: la temporalidad mayor (4D o D), H4 y H1 alineados en la misma dirección.

  Cuando eso pasa, aparece una etiqueta en el gráfico (por ejemplo "D→H4 ▲") y llega un aviso.
- **Alineación M·W·D**: puede ser total, parcial, en conflicto o sin dirección.
- **Velas proyectadas** a la derecha del gráfico para M, W, D y H4, con su CRH y su CRL.

Para que se vea H4, el gráfico tiene que estar en H1 o en una temporalidad menor.

---

# CRT Scalp · Sesiones de Londres y NY
Archivo: `crt_scalp_sesiones.pine`.

- **Cascadas cortas** (sesgo → gatillo):
  - **H1 → M15**: gráfico en 5m.
  - **M15 → M5**: gráfico en 1m.
  - **H4 → H1**: gráfico en 15m.
- **El setup solo cuenta si el gatillo se confirma dentro de la sesión.** Por defecto, Londres es de 02:00 a 05:00 y Nueva York de 07:00 a 11:00, hora de NY; en Argentina, de 04:00 a 07:00 y de 09:00 a 13:00.
- **Filtro opcional**: la temporalidad mayor (H4, o el Diario en H4 → H1) no puede ir en contra.
- **Rango de Asia** (máximo y mínimo): es la liquidez que Londres suele ir a barrer.
- En cada setup aparece una etiqueta (por ejemplo "LON ▲ H1→M15"), con el objetivo en línea discontinua y la invalidación en línea punteada, y llega un aviso.

---

# CRT Ritmo · "Un CRT diario cada semana, un CRT de 4H cada día"
Archivo: `crt_ritmo.pine`. Gráfico recomendado: H1.

- **CRT diario** ("CRT D ▲ (mar)"): es el plan de la semana. Su objetivo se dibuja con una línea discontinua.
- **CRT de 4H**:
  - **Con color**: va alineado con el CRT diario activo.
  - **★**: además el semanal va a favor.
  - **Punto gris**: no está alineado.
- **Resultado**: cada CRT se sigue hasta el objetivo (✓) o la invalidación (✗).
- **Panel completo**:
  - **Semanal**, **Semana**, **Hoy** y **Plan**.
  - **Frecuencia**: qué porcentaje de semanas tuvo un CRT diario y qué porcentaje de días tuvo un CRT de 4H.
  - **Acierto CRT D.**
  - **Acierto 4H alineado**, con el R:R medio.
  - **Acierto 4H alineado con ★** y **en velas clave** (1, 5 y 9 de NY).
  - **Acierto 4H no alineado**, para comparar.
  - **Mejor día de la semana** para el CRT diario.
- **Panel compacto**: solo lo esencial.
- **Avisos**:
  - Nuevo CRT diario.
  - CRT de 4H alineado (indica ★, vela clave y R:R).
  - Opcional: el resultado de cada uno.
