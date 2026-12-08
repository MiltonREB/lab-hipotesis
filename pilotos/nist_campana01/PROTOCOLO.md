# NIST campaña 01 — Protocolo retrospectivo fijado antes de ejecutar

Base: corrección O01 92fc6a02a644b6884417bd68a3e6bed2a018cc49.
RC1 03970c2c8128bb5f6a9c17610b8b4fdaff86a877 permanece intacto.
Piloto Chwirut1 original y corrección O01 históricos conservados.
La prueba O01 dedicada 48098971974 aprobó 20/20 y el replay; O01
gana_a_todos=false, mejora -0.023752191919462096.
La suite general 48098971752 ejecutó 463 pruebas por versión; un error
por comparar el archivo corregido contra el inventario histórico de RC1.
Se fijó git archive al commit exacto de RC1 en la rama sucesora, sin
eliminar la prueba negativa de mutación; el replay funcional usa el código actual.

## Casos adicionales

Norris (36), Pontius (40), Misra1a (14); 90 observaciones nuevas.
Con Chwirut1 (214), 304 en total. Originales públicos:
https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Norris.dat
https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Pontius.dat
https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Misra1a.dat

Modelos: Norris recta vs identidad, alternativa recta por origen;
Pontius cuadrático vs lineal, alternativa cúbico;
Misra1a saturación exponencial vs lineal por origen, alternativa saturación racional.
Regresión lineal escalada para mejorar acondicionamiento; coeficientes
devueltos a unidades originales para contrastar referencia NIST.
SciPy para ajuste no lineal; no se atribuye al motor OSL una capacidad
de ajuste numérico nativo que no posee.

Semilla 2026, 60/40 por filas, RMSE, umbral 10%, factor T03 1,
2000 remuestreos, 5 particiones alternativas, O03 activada, sello
con 61 s de separación. No se declara incertidumbre instrumental
no publicada, ni se simula holdout externo. O04 no ejecutada, no PASS.
Los datos son públicos; no es un ensayo ciego o preregistro prospectivo.
No es una validación de incertidumbre conocida. Se reserva esa campaña
para fuentes con un presupuesto instrumental documentado.

Control numérico separado: ajustar tabla completa DESPUÉS del contraste
reservado, contrastar SSE con tolerancia relativa 1e-7 y coeficientes 1e-5.
Un PASS de ejecución o de aritmética no es un veredicto científico positivo.
NIST certifica sus estadísticas de referencia, no esta plataforma.

Cada caso produce datos originales, CSV, manifiesto, preregistro,
resumen, informe, panel HTML y SHA-256. No cambiar criterios después
de observar resultados; si falla una precondición, documentar.
