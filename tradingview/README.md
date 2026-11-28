# CRT Multi-Temporalidad (TradingView)

Este indicador marca los rangos CRT (Candle Range Theory) de H1, H4, 1D, 2D, 3D, 4D y W en un solo gráfico. Es solo visual: no da entradas, ni gatillos, ni alertas.

## Qué es CRT
Cada vela de una temporalidad mayor funciona como un rango: su máximo es el techo y su mínimo el piso. El patrón se arma con dos velas cerradas:

1. **Vela 1 (rango):** su máximo y su mínimo marcan el rango.
2. **Vela 2 (manipulación):** su mecha pasa uno de los extremos de la vela 1, que es donde está la liquidez, y su cuerpo **cierra dentro** del rango.
3. **Expectativa:** que el precio vaya al **extremo opuesto** del rango.

| Tipo | Condición | Objetivo | Invalidación |
|---|---|---|---|
| ▲ Alcista | Barre el mínimo de la vela 1 y cierra dentro | Máximo de la vela 1 | Cierre debajo de la mecha |
| ▼ Bajista | Barre el máximo de la vela 1 y cierra dentro | Mínimo de la vela 1 | Cierre encima de la mecha |

Si la vela 2 barre los dos extremos (vela envolvente), el indicador no la toma como CRT.

## Cómo se ve en el gráfico
- **Caja:** el rango de la vela 1.
- **Línea sólida gruesa:** el objetivo, es decir, el extremo opuesto.
- **Línea discontinua:** el lado que fue barrido.
- **Línea punteada al 50%:** el equilibrio del rango.
- **Línea punteada fina:** la mecha de la vela 2, que es la invalidación.
- **Etiqueta** (`H4 ▲`): pasá el mouse por encima para ver los precios.
- Cuando el precio llega al objetivo (✓) o invalida el CRT (✗), el dibujo deja de extenderse y queda atenuado. Si preferís que se borre, activá "Ocultar CRT terminados".
- **Panel:** muestra el estado de cada temporalidad (Activo / Objetivo ✓ / Invalidado ✗) y el precio objetivo.

## Instalación
1. En TradingView abrí el **Editor Pine** (abajo).
2. Pegá todo el contenido de `crt_multi_tf.pine`.
3. Tocá **Guardar** y después **Añadir al gráfico**.

## Notas
- **No repinta:** solo usa velas cerradas de cada temporalidad.
- Solo se dibujan las temporalidades iguales o mayores a la del gráfico. Por ejemplo, en un gráfico de 4H no aparece H1.
- Para que quede limpio, por defecto se muestra **1 CRT por temporalidad**. Podés subir ese número en "Comportamiento".
- Según la información pública, el CRT solo, sin contexto, acierta alrededor de 45–55%. Mejora si se combina con el sesgo de la temporalidad mayor, niveles clave y el horario de sesión (Londres / NY).
