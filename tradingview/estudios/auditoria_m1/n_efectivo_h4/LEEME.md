# N efectivo de H4 (aclaración 3)

Generado con `auditoria_m1/n_efectivo_h4.py` (sha256 `4d236c8845a4734d123976223d24df640b6a431f2b9fcede7bdcc2acd9a04814`, registrado antes de la corrida).

- `resultado_n_efectivo_h4.txt`: salida completa.
- `h4_eventos_evaluados.csv`: los 120 eventos 2018–22 con estado EVALUABLE / NO EVALUABLE / NO CANDIDATO y motivo.
- `h4_referencias_usadas.csv`: las 20 referencias usadas por cada evento evaluable (y las salteadas), con fecha, hora NY, fuente, archivo BID, sha256, minutos reales, ausentes y relleno.
- `registro_descarga_ref_2016_2017.csv`: url, bytes y sha256 de los archivos BID 2016–17 (incluye los intentos fallidos y reintentos).

**No contiene rangos, compresión, señales ni resultados.** La columna `sorpresa` viene de la auditoría de consenso ya publicada.

Referencia 2016–17: 48 de 48 archivos; 47 válidas. CPI 2017-04-14 es Viernes Santo (mercado cerrado): 60 minutos de relleno, se saltea y el lookback sigue hacia atrás.
