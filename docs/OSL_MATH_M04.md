# M04 — Adaptadores de evidencia matemática

Primer adaptador: PRDU-D V2, F40, REVALIDACION_TESTIGOS.json.
SHA-256 fijado a a145e86457dc26ff25094b0de047ebd9c9534cbb22c0db7d28e774693c0ac6e4,
recalculado directamente sobre el miembro del ZIP de continuidad.

## Ejecución
Extraer el archivo JSON original del respaldo privado, sin modificar sus bytes.
python -m lab.importadores_matematicos ruta/REVALIDACION_TESTIGOS.json
python -m unittest pruebas.test_importadores_matematicos -v

El adaptador lee bytes con límite de tamaño, exige identidad SHA-256, analiza JSON
sin claves duplicadas ni constantes no finitas, comprueba los resultados por M01
y devuelve un informe JSON. No ejecuta código externo ni escribe el original.
No es un importador genérico ni una API de ejecución de motores. Las pruebas de
CI usan fixtures reconstruidas y un hash temporal autorizado solo en el test.
El archivo original no se incorpora al repositorio.

## Verificación directa del original
En esta etapa se reabrió el ZIP y se recalculó el SHA-256 y las correlaciones
N68 mediante recorrido por desplazamientos: 134 coincidencias, 34 unos,
E=14, representación LSB correcta y total binomial correcto. CD01: 196 vecinos,
139 de energía 8 y 57 de energía 9. CD05: energías 7,8,8,8,8,8,8,6,
siete intercambios y capas geodésicas 1,8,4,0,0,0,0.
No se ejecutó el adaptador completo sobre el archivo original en CI.

## Contratos pendientes
- PRDU-D V2 D39/D40: multiplicadores enteros, reconstrucción de filas LP,
  margen exacto y cobertura de árboles. El protocolo histórico F37–F40
  establece regiones parciales; no equivale a certificado de mínimo global.
- PRDU Erdős: testigo y definición de objetivo versionada.
- Packing: testigo de factibilidad, valor objetivo, comparador y certificado
  de optimalidad si existe.
- NTT: parámetros aritméticos, oráculo exacto, discrepancias y benchmark;
  no convertir rendimiento en teorema.
- PRDU-Q: evidencia de simulación, no afirmar ejecución cuántica física.
- Lean: artefacto de prueba, versión, dependencias y estado del verificador.

Estos cinco conectores y el formato histórico LP siguen pendientes; M04 es
una primera integración funcional de evidencia, no integración universal.
No copiar motores privados a OSL ni cambiar main.
