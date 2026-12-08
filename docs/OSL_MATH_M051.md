# M05.1 — Catálogo de proposiciones

Perfil de proyección: osl-math-propositions-v1. Se añade un módulo de
solo lectura sobre el registro v1, sin modificar sus doce archivos fijados.
Base: los cuatro registros canónicos M02 y sus resultados recalculados.
Los enunciados son reformulaciones de trabajo de la evidencia histórica,
no transcripciones literales de los archivos originales.

## Clasificación inicial
- F40-N68: cota superior existencial, no óptimo global.
- F40-CD01: mínimo local estricto para vecindad por intercambio, no
  demostración de suboptimalidad.
- F40-CD05: distancia restringida exacta de un par fijo, no propiedad universal.
- F05-EQUIVALENCIA: equivalencia condicional general documentada, pendiente
  de revisión independiente y formalización. No afirma que las condiciones
  equivalentes sean verdaderas en todo grafo.

El catálogo exige identidad de evidencia M02 y referencia/hash de procedencia
canónicos. Vincula cada proposición al digest y versión del evento auditado.
Ausencias o versiones con referencia alterada se excluyen explícitamente.
El hash de la proposición vincula su contenido; no autentica autoría ni
demuestra el enunciado. La novedad queda NO_EVALUADA y no se otorga
certificación formal. Otros registros de los nueve contratos siguen
disponibles en SQLite pero no se convierten automáticamente en proposiciones.
No es aún un editor general de enunciados ni un catálogo de toda la investigación.

## Reproducción
python -m herramientas.verificar_osl_math_v1
python -m unittest pruebas.test_proposiciones_matematicas -v
python -m herramientas.registro_osl_math --db registro.sqlite iniciar
python -m herramientas.catalogo_osl_math --db registro.sqlite

Cinco grupos de pruebas: clasificación y vínculo a eventos, alcance,
referencia alterada, ausencia y exclusión de controles sintéticos,
determinismo y ancla externa. CI pendiente al redactar.

## Siguiente
M05.2: búsqueda bibliográfica con consultas reproducibles y referencias
precisas por proposición; separar antecedentes equivalentes, relacionados
y ausencia de antecedentes encontrados. No declarar novedad por ausencia
de resultados de búsqueda. M05.3: revisión matemática y vínculo formal
exacto; M06: panel e informes. Persisten las obligaciones de integración
nativa M04. No modificar main ni motores congelados.
