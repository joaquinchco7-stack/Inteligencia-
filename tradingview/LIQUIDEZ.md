# Liquidez estimada · Mapa de calor

Archivo: `liquidez_mapa.pine`. Es un indicador independiente, pensado para usar junto con el KOL.

Pine Script no tiene acceso al libro de órdenes ni a las liquidaciones reales de los exchanges. Por eso este indicador **estima** dónde está la liquidez a partir del precio y el volumen.

## Qué muestra
- **BSL / SSL**: máximos y mínimos que todavía no fueron barridos, donde se juntan los stops. Cuando hay máximos o mínimos iguales, suman toques (×2, ×3…) y se ven más brillantes.
- **PDH / PDL / PWH / PWL**: el máximo y el mínimo del día anterior y de la semana anterior.
- **Liquidaciones estimadas (cripto)**: desde cada pivote con volumen, se calcula dónde se liquidarían las posiciones a 25x, 50x y 100x. Las zonas donde se superponen se ven más calientes.
- **Mapa lateral**: suma todo por nivel de precio y lo muestra a la derecha del gráfico, como el mapa de Coinglass.
- **Panel**: muestra el "imán" más fuerte arriba y abajo del precio actual.

Cuando el precio barre un nivel, ese nivel desaparece.

Colores, de menos a más liquidez: violeta → verde azulado → amarillo.
