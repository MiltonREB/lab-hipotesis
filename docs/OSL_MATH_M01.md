# OSL-MATH M01 — evidencia discreta

Extensión experimental independiente del protocolo cuantitativo v1.1.0.
No modificar main, ni los motores fuente. El módulo no requiere instalar PRDU.
Fuente histórica: PRDU_D_V2_Continuidad_tecnologica_F40, archivo
REVALIDACION_TESTIGOS.json; convención de signos de fase40/verify38.py.

## Evidencia
- N68: máscara balanceada, 34 unos, 134 correlaciones con signo recalculadas,
  E=14; cota superior, no óptimo global.
- CD01: 196 vecinos de intercambio; 139 con E=8 y 57 con E=9, estado E=7.
  Mínimo local estricto, no certifica por sí solo que no sea óptimo global.
- CD05: camino factible de siete pasos con máximo E=8. Distancia libre seis;
  capas geodésicas factibles [1,8,4,0,0,0,0]. Por tanto la distancia bajo
  cap8 entre esos dos estados es siete. No implica una propiedad universal.
- F05: demostración escrita de equivalencia estructural, no formalizada aquí.

Los tres casos computacionales fueron recalculados en una ejecución local
independiente leyendo el archivo de evidencia. La suite del repositorio
contiene cuatro casos unittest, incluidos controles negativos. No se declara
aprobación de CI hasta disponer de su ejecución.

## Ejecución
python -m unittest pruebas.test_descubrimientos -v

## Próximas puertas
M02: registro de proposiciones, dominio, cuantificadores, procedencia, hashes,
tipo de evidencia y estados independientes de validez, alcance y novedad.
M03: verificador de certificados de exclusión y cobertura de particiones.
M04: adaptadores de solo lectura para PRDU-D V2 y otros motores.
M05: revisión bibliográfica y enlace a demostraciones formales (Lean).
M06: panel de descubrimientos, exportación y auditoría de regresión.

Una cota superior jamás acredita optimalidad. Un certificado no acredita
novedad bibliográfica. Una comprobación finita no acredita una ley universal.
No se modifica el protocolo T01–T12 en M01.
