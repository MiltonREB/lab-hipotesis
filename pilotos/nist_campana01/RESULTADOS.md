# Campaña NIST 01 — resultados oficiales
Fecha: 2026-12-08.
RC1 histórico: 03970c2c8128bb5f6a9c17610b8b4fdaff86a877.
Código de campaña: 0bb3d49cb0ed13ef96a0c8b26b45f84e424fbfb3.
Run 48100125889: SUCCESS, tres trabajos aprobados.
Chwirut1 original run 48097589215; replay O01 corregida run 48098971974.

| Caso | N | Cal | Res | RMSE base | RMSE hipótesis | RMSE alternativa | T aprobadas | Pendientes | Veredicto |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Chwirut1 (O01 corregida) | 214 | 128 | 86 | 4.3391569675 | 3.4402530002 | 3.3604352962 | 10 | T03,T10 | NO_PRESENTADA |
| Norris | 36 | 22 | 14 | 1.1955273791 | 0.8972035674 | 0.9184481513 | 10 | T07,T10 | NO_CORROBORADA |
| Pontius | 40 | 24 | 16 | 0.001615318674 | 0.000158391696 | 0.000154332484 | 11 | T10 | PENDIENTE |
| Misra1a | 14 | 8 | 6 | 2.580703775 | 0.108904542 | 0.067040950 | 11 | T10 | PENDIENTE |

304 observaciones distintas, 182 de calibración y 122 reservadas.
42/48 controles T aprobados, 6 pendientes, 0 fallidos.
No se cuentan los replays como nuevos experimentos independientes.
No hay corroboración provisional en ningún caso.

## Comparaciones
Norris mejora +24.9533%, IC95 [-40.0346%,57.0513%]. O03 no estable,
deriva 0.095286. O01 supera la recta por origen por 2.3131% puntual.
Pontius +90.1944%, IC95 [87.0950%,93.1835%]; O01 -2.6302%.
Misra1a +95.7800%, IC95 [94.9572%,97.0465%]; O01 -62.4448%
(relativo a alternativa). La alternativa reduce RMSE frente a la
hipótesis por 38.44%, sólo seis datos reservados.
Chwirut1 +20.72%, IC95 [6.80%,32.21%], O01 -2.3752%.
Los IC son bootstrap por filas, no por bloques dependientes.
O01 usa mejoras puntuales y no demuestra superioridad estadística.

## Referencias numéricas NIST de tabla completa
Norris SSE error relativo 3.069887334109232e-14,
coeficientes 4.780353051955831e-13 máximo.
Pontius SSE error relativo 8.537664521019055e-14,
coeficientes 2.7771214592874206e-12 máximo.
Misra1a SSE error relativo 3.5459775872921935e-11,
coeficientes 1.56374879077737e-8 máximo.
Chwirut1 original SSE error relativo 3.9217924841898476e-12.
Ajustes externos NumPy/SciPy; NIST no certifica OSL.

## Artefactos de GitHub (digests declarados)
Norris 16186661166, SHA256 f32768d03319ad59aa1b36d577be84b95d27605cd4bbc12533335568f27e5e1f.
Misra1a 16186555279, SHA256 9dd11c4c0b8fdec32ffce7ff21263bab626180af18144441295ca13c5bb6eb1b.
Pontius 16185678283, SHA256 92be33a945a813be07d9454337f379c9bdf266265e47e8253217afde82ab1a4c.
Retención temporal hasta 2027-03-08. Los bytes de ZIP no se verifican
independientemente en esta nota.

## Siguiente campaña
Buscar datos con incertidumbre experimental documentada y una fuente
externa comparable realmente independiente; no usar incertidumbre del
coeficiente ajustado ni RMSE reservado como presupuesto instrumental.
Identificar unidades y niveles de cobertura de incertidumbre.
No modificar T10, T07 ni las particiones retroactivamente.
O02 no requerida en los tres nuevos casos por falta de 30 filas reservadas.
O04 no ejecutada: ningún holdout externo; O05 no requerida.
Regresión general run 48100125659 todavía en ejecución al redactar.
RC1 y main no se modifican. No declarar sucesor aceptado aún.
