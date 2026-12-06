# Confirmación de JARVIS sobre la aclaración 3 (2026-12-06)

La aclaración 3 (sha256 `9e2b8b0f…b1acf`) queda **aceptada sin cambios**. No hace falta una versión 2. La v1 y las aclaraciones 1 y 2 siguen intactas.

1. **H4 — consenso**
   - Los eventos de referencia no requieren consenso FF verificado.
   - El evento evaluado requiere consenso VERIFICADO, sorpresa sobre el umbral y datos de precio completos.
   - La dirección de la entrada sigue saliendo del signo de la sorpresa.
   - No se permiten operaciones en eventos evaluados sin consenso verificado.
2. **H4 — rango previo:** se confirma la definición de la aclaración 3 (A.3). Se agregan dos requisitos de documentación:
   - Para cada evento evaluado se listan los 20 eventos de referencia usados, con fecha, fuente, calidad y disponibilidad de datos.
   - La conversión UTC/Nueva York se hace fecha por fecha, con horario de verano (zoneinfo `America/New_York`), nunca con un desfase fijo.
3. **Holm**
   - Se mantiene la familia de 5 hipótesis, con α familiar de 0,05.
   - El denominador no se reduce.
   - Si solo se evalúa H3, p < 0,01 se informa como **Bonferroni conservador**, no como Holm completo.
   - Si se evalúan varias hipótesis, se informa Holm completo: p-valores originales, ordenados y ajustados.
4. **Límites sin cambios.**
   - La calibración de 44 días tiene que estar completa antes de correr H3.
   - No se calcula ninguna señal ni resultado antes de que se completen y aprueben:
     - el informe definitivo de aptitud;
     - el N efectivo de H4;
     - el estado de H1/H2;
     - el checklist de integridad de H3.
