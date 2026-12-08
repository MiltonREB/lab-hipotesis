# M06.3 — Explorador de certificados

M06.2 aprobado en CI 47984422813 (seis grupos). El explorador consume
el panel y el historial SQLite auditado, con head fijado y digest del
panel comprobado por la CLI. No modifica registros ni los 12 archivos
del perfil v1.

## Uso
python -m herramientas.panel_osl_math --db registro.sqlite --output panel_cert --grafo --certificados

Genera los cuatro archivos de M06.2 más certificados.html y
certificados.json. --certificado RUTA_ZIP solicita una comprobación de
integridad del paquete P04; sin ZIP se presenta el resultado histórico
documentado. --head DIGEST permite exigir el ancla externa.

## Alcance
- Certificado P04: 19 teoremas compilados, 7 objetivos auditados,
  seis archivos con SHA-256, identificadores de ejecución/artefacto,
  revisión Lean, código, evidencia original, enunciado y alcance.
- Reportes LEAN normalizados: se muestran todas las versiones, incluso
  no vigentes y con política incompatible. Su existencia no aumenta
  el conteo de certificados. La comprobación del contrato no equivale
  a autenticidad, prueba formal, ni replay de un checker.
- No se ejecuta Lean, Nanoda ni código suministrado por el usuario.
- No se extraen dependencias lógicas ni se confirma originalidad.
- El explorador inicial se limita a P04 y reportes LEAN; no es un
  catálogo genérico de certificados de los otros ocho contratos.
- Exportación local estática, sin recursos externos ni JS, no atómica.
  Revisar información privada antes de compartir.

## Validación
python -m unittest pruebas.test_explorador_certificados -v

Siete grupos: inventario, separación de reportes compatibles e
incompatibles, exclusiones, determinismo/ancla, escape HTML, rechazo
de ZIP inválido y CLI integral con panel/grafo/explorador.
El fixture de 308 objetivos es sintético; no representa una nueva
ejecución del motor NTT ni una comprobación real de Nanoda.
Sin paquete, métricas iniciales esperadas: 1 certificado vinculado,
19 teoremas, 7 objetivos, 0 reportes, 0 paquetes reverificados,
0 replays nuevos. CI pendiente al redactar.

## Continuidad
M06.4: informe científico automático con métricas, enunciados,
evidencia, limitaciones, huellas y pendientes; conservar diferenciación
entre resultados certificados y declarados.
M06.5: interfaz de asistencia de investigación con consultas trazables.
M06.6: auditoría, congelación y reproducibilidad. Obligaciones M04 y
Nanoda se mantienen. Main y motores originales intactos.
