# M06.4 — Informes científicos reproducibles

M06.3 aprobado: CI 47985018803, siete grupos. La nueva proyección
combina panel, grafo y explorador de certificados, exige el mismo head
y contrasta sus huellas. No altera la base ni promueve veredictos.
El informe usa los enunciados canónicos y conserva el estado histórico
M05.1 separado del certificado Lean posterior.

## Uso
python -m herramientas.panel_osl_math --db registro.sqlite --output panel_informe --grafo --certificados --informe

Genera nueve archivos: panel, grafo y certificados (HTML/JSON) más
informe.html, informe.txt e informe.json. HTML imprimible desde navegador,
sin recursos externos. No genera automáticamente PDF ni DOCX.
--head permite exigir ancla externa; --certificado RUTA_ZIP solicita
comprobación local del paquete P04.

## Contenido
Resumen cuantitativo, método, huellas, proposiciones, hipótesis,
alcance, límites, bibliografía, testigos derivados, certificación,
axiomas, reportes declarados, exclusiones y obligaciones pendientes.
No se atribuye originalidad ni rendimiento no medido. Un informe
no equivale a artículo publicado, revisión por pares o nuevo replay.
JSON determinista, digest de la proyección sin su propio campo hash.
No es firma digital. Exportación local no atómica; revisar privacidad.

## Validación
python -m unittest pruebas.test_informe_osl_math -v
Siete pruebas: inventario, contenido, determinismo, exclusiones,
reporte no certificado, HTML/ZIP inválido y CLI integral de nueve archivos.
El fixture Nanoda es sintético. CI pendiente al redactar.

## Continuidad
M06.5: consultas de investigación asistida mediante catálogo auditado,
respuestas vinculadas a evidencia, sin inventar demostraciones ni
realizar escrituras automáticas. Integración con LLM será una extensión
separada y no se presupone disponible. M06.6: auditoría y congelación.
Obligaciones M04, prioridad científica y replay Nanoda permanecen abiertas.
Main, perfil v1 y motores originales intactos.
