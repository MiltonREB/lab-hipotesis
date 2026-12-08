# M04.4 — Packing de conjuntos no ponderado

El repositorio prdu-packing-engine, rama main, commit
eff5c89ae09321bb093feca8d47460ade43253a7, solo presenta README.md.
La integracion toma como referencia la interfaz packing del motor general:
prdu-d-general-engine/examples/packing.json (blob 4cd39a0d4d28394eccf7bd31f05464007fee06eb)
y examples/exact_packing.json (blob 34af10ea2e54bfaf3a1bf9beb97167ee6be9b8f3).
Se leyo asimismo prdu/verify.py para confirmar el contrato de factibilidad.
No se importa ni ejecuta el motor original.

## Evidencia directa
Enumeracion independiente en JavaScript de los documentos fuente:
- packing.json: 32 subconjuntos, 15 factibles, optimo 3.
- exact_packing.json: 16 subconjuntos, 10 factibles, optimo 3.
En ambos casos el testigo B,C,D y la cobertura r1,r2,r3 coinciden en valor 3.
La prueba independiente no es una ejecucion del adaptador Python sobre esos
archivos. Los tests Python usan instancias equivalentes con identificadores
renombrados. Incluyen una campana determinista de 32 instancias, 2048
subconjuntos enumerados, controles negativos y verificacion de hashes.
Su resultado queda condicionado a CI.

## Justificacion
Si un conjunto de recursos H intersecta cada candidato y los candidatos
seleccionados no comparten recursos, cada candidato seleccionado puede
asociarse a un recurso diferente en H. Su cantidad no excede |H|.
Un testigo factible de tamaño |H| prueba optimalidad. Una brecha positiva
no prueba suboptimalidad, solo que las cotas presentadas no coinciden.
Sin cobertura se usa la cota trivial por numero de candidatos.

## Uso
from lab.adaptador_packing import leer_instancia, verificar
i, sha = leer_instancia("instancia.json")
r = verificar(i, ["B","C","D"], 3, ["r1","r2","r3"])

python -m unittest pruebas.test_adaptador_packing -v

## Alcance
No ponderado, recursos de capacidad 1, candidatos no vacios. Rechaza
duplicados, identificadores ambiguos, parametros de otros modelos, objetivos
inconsistentes y coberturas invalidas. El hash de bytes de entrada difiere
del hash del modelo normalizado; ninguno autentica procedencia por si solo.
No cubre packing geometrico, restricciones industriales ni certificados
generales MILP. No se mide rendimiento ni se declara novedad.
Falta recuperar artefactos del motor Packing especializado y persistir
resultados en el catalogo M02. Siguiente: M04.5 NTT (exactitud aritmetica,
proveniencia, comparadores; rendimiento separado de correccion).
No modificar main ni motores congelados.
