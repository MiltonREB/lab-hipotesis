# M02 — Biblioteca matematica piloto

Rama investigacion/osl-math; no modifica main, ni T01–T12.
Cuatro entradas canonicas del respaldo F40. Cada entrada contiene identificador,
enunciado, dominio, tipo, alcance, referencia al archivo fuente y SHA-256.
La validez se deriva al ejecutar verificadores M01; la novedad siempre queda
NO_EVALUADA. F05 conserva PENDIENTE_REVISION (prueba escrita, no prueba Lean).
El digest del registro es distinto del hash de los bytes del artefacto original.

## Uso
python -m lab.biblioteca_matematica
python -m unittest pruebas.test_descubrimientos pruebas.test_biblioteca_matematica -v

El catalogo se imprime como JSON. No ejecuta programas externos ni carga datos
arbitrarios como codigo. El piloto rechaza registros no canonicos o alterados;
todavia no es un sistema de alta libre de descubrimientos. La comparacion con
registros canonicos no es una firma digital ni un sello temporal externo.

## Evidencia y procedencia
En la auditoria local se leyeron del ZIP F40 REVALIDACION_TESTIGOS.json y
notas_consulta/fase05/fase5/THEOREM.md, se calcularon sus SHA-256 y se
recalcularon con un algoritmo independiente las 134 correlaciones N68, los
196 vecinos CD01 y el camino y capas geodesicas CD05. Coinciden con la fuente.
Los originales permanecen en el respaldo del investigador; no se redistribuyen
en este commit. verificar_fuente permite comprobar su identidad byte a byte
si se dispone del archivo local. El catalogo no afirma que esa comprobacion
se haya ejecutado en CI.

## Puertas siguientes
M03: formato de certificados de exclusion, comprobacion de cobertura disjunta,
oraculo independiente, controles de corrupcion, veredictos separados para cotas
inferiores y optimos. No tratar certificados parciales como prueba completa.
M04: importadores de solo lectura con registro versionado de origen, relaciones
y dependencias; sin incorporar motores privados al codigo Apache por defecto.
M05: revision humana/formal y contraste bibliografico.
M06: panel y exportacion reproducible.

Estado: implementacion piloto M02; certificacion completa condicionada a CI.
