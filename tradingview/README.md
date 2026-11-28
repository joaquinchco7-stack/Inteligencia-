# CRT Multi-Temporalidad + Sesgo (TradingView)

Este indicador marca los rangos CRT (Candle Range Theory) y te **avisa solo cuando un CRT de menor temporalidad (H4, H1...) va en la misma dirección que el sesgo** de la temporalidad mayor (D, 2D, 3D, 4D, W). No da entradas ni gatillos.

## Funciona con TradingView gratis
Las velas de **2D, 3D, 4D y 5D** no se piden a TradingView, porque esas temporalidades requieren plan pago. El script las **arma agrupando velas diarias**, que son gratis. H1–H4, 1D, W y M se usan directo.
- **Conteo de días:** en *Auto*, cripto cuenta días corridos (24/7) y forex, índices y acciones cuentan días hábiles (Lun–Vie).
- **Desfase de anclaje:** corre el día en que arranca cada vela de varios días. Sirve para hacerlas coincidir con las de otra plataforma o con las de un amigo que tenga el plan pago.
- Es una **estimación muy cercana**. El máximo, el mínimo y el cierre son exactos para el grupo de días que se elige; lo único que puede cambiar respecto de TradingView pago es en qué día empieza cada vela.

## Sesgo
- **Temporalidad del sesgo:** D, 2D, 3D, 4D, W... Su CRT se dibuja con borde grueso y la etiqueta `SESGO D ▲`. Ese es el "punto" al que vas.
- **Cómo se define el sesgo:**
  - *CRT de la TF de sesgo* (por defecto): la dirección del CRT activo de esa temporalidad. Cuando llega al objetivo o se invalida, el sesgo queda **neutral** hasta que se forme otro.
  - *Estructura*: es alcista si la última vela cerró por encima del máximo de la anterior, y bajista si cerró por debajo del mínimo.
  - *Manual*: vos elegís alcista o bajista.
- **Filtro:** con sesgo alcista solo aparecen CRT ▲ de H4/H1 (y al revés con sesgo bajista). Si el sesgo está neutral, no aparece ninguno; esto se puede cambiar.
- **Avisos:** en TradingView, *Crear alerta → Condición: CRT MTF → "Cualquier llamada a la función alert()"*. El mensaje dice: TF, dirección, punto del sesgo, objetivo e invalidación.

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
- **Panel:** arriba muestra el sesgo (dirección y punto objetivo). Debajo, el último CRT alineado de cada temporalidad, con su estado y su objetivo.

## Instalación
1. En TradingView abrí el **Editor Pine** (abajo).
2. Pegá todo el contenido de `crt_multi_tf.pine`.
3. Tocá **Guardar** y después **Añadir al gráfico**.

## Notas
- **No repinta:** solo usa velas cerradas de cada temporalidad.
- Solo se dibujan las temporalidades iguales o mayores a la del gráfico. Por ejemplo, en un gráfico de 4H no aparece H1.
- Para que quede limpio, por defecto se muestra **1 CRT por temporalidad**. Podés subir ese número en "Comportamiento".
- Según la información pública, el CRT solo, sin contexto, acierta alrededor de 45–55%. Mejora si se combina con el sesgo de la temporalidad mayor, niveles clave y el horario de sesión (Londres / NY).
