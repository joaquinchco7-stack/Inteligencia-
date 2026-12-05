# ARCHIVADO — no válido para la calibración actual

Archivado el 2026-12-05 por pedido de JARVIS (ronda 5, punto 2). Los archivos se movieron sin cambios (`git mv`, historial intacto). No se borró ningún registro.

| Archivo | Qué era | Por qué no vale para la calibración actual |
|---|---|---|
| `auditoria_slippage.py` | Medición del slippage por hueco en el stop (ronda 3) | Usó M1 FundedNext **2024–2026**. 2025+ es período cerrado: no puede alimentar la calibración. |
| `resultado_auditoria_slippage.txt` | Su salida | Igual que arriba. Además midió entradas cada 30 min y el minuto 08:30/14:00, que no es la ventana de exposición de H1/H2 (08:35→10:30) ni de H3 (14:30→15:55). |
| `resultado_simulador_fondeo_v2.txt` | Simulador v2 con escenarios S2/S3 | Los parámetros de S2 y S3 (2,5 % de saltos, media 1,75R, tope 6,6R) salieron de la medición anterior. |

**Conclusiones de la ronda 3 que NO deben reutilizarse como confirmadas:**
- "10–15 % de las evaluaciones mueren por un salto en el stop".
- "S3 afecta directamente a H1/H2".

La auditoría 2024 no observó ningún hueco en las ventanas reales de exposición (0 de 301 stops, 0 de 32 días). Eso tampoco prueba que el riesgo sea cero: la cota superior al 95 % es de 9,4 % de los días, y M1 no ve el slippage dentro del minuto.

**Referencia vigente:**
- `auditoria_simulador_v2.py` → `resultado_auditoria_simulador_v2.txt`
- `auditoria_simulador_v2_paquete.py` → `resultado_auditoria_simulador_v2_paquete.txt` (hashes, parámetros, distribución, extremos, error de calibración)

`simulador_fondeo_v2.py` sigue en uso **solo** para el escenario S0 (sin slippage) y las reglas de FundedNext. Sus escenarios S2/S3 quedan sin calibración válida.
