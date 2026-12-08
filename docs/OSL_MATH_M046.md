# M04.6 — Auditor de simulación de estados puros

No se localizaron los paquetes de implementación PRDU-Q y PRDU-Cubit
en los resultados de búsqueda accesibles. Este es un contrato nuevo y
propuesto, no un importador nativo ni una validación de dichos motores.
No se utilizan hipótesis físicas PRDU ni se modifica ningún motor.

## Contrato
Modelo pure-state-gates-lsb-v1: estado inicial |0...0>, qubit 0 es el
bit menos significativo; 1 a 8 qubits, hasta 1000 compuertas X,Z,H,S,T,CX.
Amplitudes complejas en orden de base computacional, como pares [real,imag].
No mide, no simula ruido ni admite estados mixtos.
Tolerancia absoluta fija 1e-9 para norma cuadrada, amplitudes después de
alinear fase global y probabilidades. Comparar probabilidades por sí solas
no basta: una fase relativa incorrecta puede alterar interferencias.
El veredicto es numérico, no prueba de exactitud algebraica ni formal.
No se atribuye aceleración, ejecución cuántica física ni novedad.

## Evidencia programada
Siete grupos unittest: Bell, GHZ, convención de bits, fases, controles
negativos, límites, archivos y 128 circuitos aleatorios de 12 compuertas
contra un oráculo denso matriz-vector independiente de los índices por pares
del simulador de referencia. Casos de 1 a 4 qubits en la campaña aleatoria;
8 qubits es límite implementado, no campaña exhaustiva.
Resultado de CI pendiente al registrar esta especificación.

## Reproducción
python -m unittest pruebas.test_adaptador_q -v

from lab.adaptador_q import importar
r=importar("estado.json")

Ejemplo JSON:
{"modelo":"pure-state-gates-lsb-v1","qubits":1,"gates":[{"gate":"X","target":0}],"amplitudes":[[0,0],[1,0]]}

## Pendientes
Recuperar artefactos de PRDU-Q y PRDU-Cubit, confirmar su semántica,
representación y objetivos (pueden no usar vectores de estado), adaptar
solo formatos compatibles, auditar resultados reales y posteriormente
medir rendimiento frente a oráculos apropiados. No declarar ventaja
cuántica. Persistencia en biblioteca M02 pendiente.
Siguiente M04.7: contrato de artefactos Lean 4 y evidencia de replay,
distinguiendo demostración escrita de verificación por kernel.
Main y motores congelados permanecen intactos.
