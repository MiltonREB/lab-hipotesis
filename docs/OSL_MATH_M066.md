# M06.6 — Candidato integrado RC1

M06.5 aprobado en CI 48068010244 (ocho grupos).
La línea base del candidato es 2560fd78ba7c6d3abab2b33b66a6b6d376dbcb9b.
Se consultó el árbol Git completo: 153 archivos, sin truncamiento.
Los 12 blobs del perfil v1 coinciden con su manifiesto original.
Main observado: cf030202bc652a490dba241d2485eb0154b7ac1e; no se escribe en main.

## Puerta de aceptación
- Manifiesto completo de 153 archivos base con tamaño y blob Git SHA-1.
- Cinco archivos adicionales de auditoría permitidos explícitamente.
- Verificación de bytes del árbol y del inventario Git; SHA-256 calculado
  para los 158 archivos y verificación adicional de los 12 congelados v1.
- Dos bases M02 independientes y dos procesos con PYTHONHASHSEED=0 y 127.
- Comparación bit a bit de nueve exportaciones y seis respuestas JSON.
- Comprobación de que cada proyección conserva el mismo head y digest
  del panel/informe, y de que las consultas no modifican la base.
- Workflow dedicado con artefacto histórico real P04, digest ZIP fijado
  y verificación interna por el módulo existente.
- Suite convencional Python 3.10/3.12 conserva pruebas de regresión.

Auditoría local directa del ZIP P04 recuperado: 4893 bytes, SHA-256
6bb2cf665fd6c7d6c80c3c260563a134e575361cbcf1f93324024bfc49d2f42e,
7 miembros, CRC correcto, 6/6 hashes internos; 19 declaraciones theorem
y 7 líneas de axiomas. No se vuelve a ejecutar Lean en esta puerta.

## Reproducir
python -m herramientas.auditar_osl_math_rc1
python -m herramientas.auditar_osl_math_rc1 --certificado RUTA_ZIP
python -m unittest pruebas.test_osl_math_rc1 -v

El workflow usa el artefacto 16133836084 de GitHub Actions, cuya retención
es temporal; conservar copia local para ejecuciones posteriores.
Los runs intermedios pueden fallar por inventario todavía incompleto:
la aceptación corresponde al commit que incorpora los cinco archivos.
La comparación es dentro de cada entorno, no garantiza identidad
entre todos los sistemas operativos. Se comprueban bytes y rutas, no
permisos ejecutables en disco. No hay firma digital ni dependencias
externas plenamente fijadas. El manifiesto no fija los propios cinco
archivos de auditoría; sus SHA-256 se registran durante la ejecución.
No crear etiqueta de release ni declarar RC1 aprobado hasta CI y
auditoría dedicadas PASS; conservar el commit exacto.

## Obligaciones abiertas fuera de RC1
Integración nativa M04, originalidad/prioridad, replay independiente
Nanoda, eliminación formal de ciclos y mínimo desde finitud,
integración LLM, servicio multiusuario y autenticación.
No confundir un candidato local reproducible con cierre científico,
producto comercial terminado o publicación revisada por pares.
Perfil v1, main y motores originales intactos.
