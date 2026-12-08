# M04.2 — Certificados históricos de raíz

Fuente: ZIP privados originales F39 y F40 dentro del respaldo de continuidad F40.
Revalidación local de los 54 certificados con el nuevo algoritmo de filas
dispersas por desplazamiento, exclusivamente enteros, sin ejecutar código
histórico ni importar SciPy. Se comprobó el margen exacto declarado.

| Fase | Comprobaciones | Distintos por región y certificado | Margen mín | Margen máx |
|---|---:|---:|---:|---:|
| 39 | 21 | 8 | 1 | 67036 |
| 40 | 33 | 11 | 33 | 61552 |

F40: 11 regiones certificadas h13 mutuamente disjuntas, 210181268
configuraciones balanceadas sobre 212885424 del conjunto regional.
Las 2704156 restantes no disponen de certificado externo de descarte.
No se demuestra mínimo global N68. F39 contiene regiones potencialmente
solapadas; no sumar coberturas como estados únicos.

El verificador reconstruye filas válidas para toda completación balanceada:
balance, correlaciones parciales (nivel 38), productos binarios y
restricciones de cardinalidad de productos (nivel 40).
Multiplicadores enteros positivos agregan desigualdades. Si el mínimo de
la expresión agregada sobre la caja binaria (o cardinalidad fija de
variables simples, nivel 38) supera estrictamente su RHS, la región es
infactible. Se rechazan índices duplicados, pesos no positivos, margen
incorrecto y formatos desconocidos. Esto no constituye formalización Lean.

Reproducción:
python -m unittest pruebas.test_certificados_historicos -v
python -m herramientas.auditar_f39_f40 39 ruta/PRDU_D_Dinamicas_Fase39.zip
python -m herramientas.auditar_f39_f40 40 ruta/PRDU_D_Dinamicas_Fase40.zip

Los ZIP no se publican. La herramienta nueva fija los SHA-256 de los archivos
originales; la corrida local usó directamente el verificador sobre sus
checkpoints. CI de los tests nuevos aún pendiente al redactar.

Siguiente: M04.3 adaptador Erdős y contratos versionados de procedencia,
después Packing, NTT, PRDU-Q y Lean. No cambiar main ni motores congelados.
