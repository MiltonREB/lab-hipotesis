# M06.2 — Grafo de procedencia científica

M06.1 aprobado: CI 47983560294. La proyección del grafo se construye
sobre el panel y la cadena auditada, fijando el head y verificando el
digest del panel antes de exportar. No modifica los registros.

## Tipos de nodos
EVIDENCIA_VERSION, PROPOSICION, REFERENCIA, CERTIFICADO_LEAN,
OBJETIVO_FORMAL, PROPOSICION_DERIVADA, TESTIGO_EXTERNO.
Cada evento histórico conserva su digest, secuencia y vigencia.
Las relaciones declaradas DEPENDE_DE, CONTRASTA_CON, RELACIONADO_CON
no se consideran dependencias lógicas demostradas. SUSTITUYE es
historial, no implicación. El certificado vinculado conserva alcance
y estado de integridad; sus objetivos auditados no son una extracción
de dependencias del kernel Lean. El testigo externo no se atribuye a PRDU.

## Uso
python -m herramientas.panel_osl_math --db registro.sqlite --output panel_grafo --grafo

Genera index.html, panel.json, grafo.html, grafo.json. Vista navegable
de adyacencias con enlaces locales, no un layout gráfico interactivo.
Sin JavaScript, servidor ni recursos remotos. Exportación no atómica;
revisar antes de compartir por posibles identificadores privados.
Límites de proyección: 10000 nodos y 100000 aristas; la auditoría previa
todavía procesa el historial completo. Digest no es firma digital.

Inventario esperado M02: 22 nodos, 21 aristas, 7 objetivos formales,
4 fuentes bibliográficas, cero relaciones declaradas entre eventos
y cero dependencias lógicas extraídas. No son 22 descubrimientos.

## Validación
python -m unittest pruebas.test_grafo_osl_math -v
Seis grupos: inventario, versiones y enlaces, exclusión de certificado,
determinismo/ancla, escape HTML y CLI integrada. La primera revisión
de pruebas tenía una expectativa de 20 aristas, corregida a 21
(4 respaldo + 7 bibliográficas + 1 certificado + 7 objetivos + 2 testigos).
Usar CI del commit integrado, no el intermedio previo a la CLI.
Pendiente validación al redactar.

## Siguiente
M06.3: explorador de certificados con identificación exacta, alcance,
axiomas, artefactos y separación entre evidencia histórica, integridad
local y replay nuevo. Pendientes M04 y Nanoda se mantienen.
Main, perfil v1 y motores congelados intactos.
