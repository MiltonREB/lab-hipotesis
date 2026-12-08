# M04.9 — Perfil de verificadores v1 (candidato)

Fuente fijada: 26cae626cab4c5012fc16ee8bcc0b2042040813a.
docs/OSL_MATH_V1_MANIFEST.json fija 12 archivos por SHA-256 y blob Git.
No se modifica ninguno de los doce archivos fijados. El perfil no es una
firma digital ni cubre dependencias del entorno o la totalidad del repositorio.
El esquema de evento sigue siendo 1. El perfil es candidato hasta CI.

## Reproducción
python -m herramientas.verificar_osl_math_v1
python -m unittest pruebas.test_osl_math_v1 -v

Tres pruebas: inventario de hashes completo, detección de mutación en copia
temporal y ciclo CLI iniciar/auditar/registrar/repetir/versionar/retener FAIL/
rechazar ancla obsoleta. No se publica una base de datos con evidencia privada.

## Política de evolución
Conservar commit y manifiesto anteriores. No editar perfil v1 para ocultar
una diferencia. Crear perfil v2 y migración explícita si cambia la semántica;
preservar eventos originales, registrar relación entre exportaciones y
recalcular veredictos separadamente. Auditar con el código fijado correspondiente
antes de migrar. El piloto no implementa migración ni despacho por versión
de verificador, ni hace obligatorio el chequeo del perfil en cada escritura.
Guardar head y manifiesto en ubicación independiente de la base.

## Matriz de cierre
| Componente | Software | Evidencia real / pendiente |
|---|---|---|
| M01-M03 | CI PASS | testigos originales y óptimos piloto; no óptimo N68 |
| PRDU-D V2 | CI PASS | testigos F40 y certificados históricos regionales; auditoría integral de ZIP pendiente |
| Erdős | CI PASS | recuperar repositorio y formato nativo |
| Packing | CI PASS | ejemplos motor general; recuperar motor especializado |
| NTT | CI PASS | contrastar artefactos binarios reales, campaña de rendimiento |
| Q/Cubit | CI PASS | recuperar motores, semántica y resultados nativos |
| Lean/Nanoda | CI PASS | referencia documental, replay y enlace a enunciados pendientes |
| Registro M04.8 | CI PASS | local SQLite; no multiusuario |
| Perfil/CLI M04.9 | CI pendiente | congelación candidata |

Los PASS de contratos no certifican los motores productores ni su integración
nativa. No cerrar M04 globalmente mientras falten artefactos. M05 puede
avanzar sobre proposiciones ya disponibles sin alterar esas obligaciones.

## Siguiente
M05.1: catálogo de enunciados, cuantificadores, supuestos, contraejemplos,
alcance y evidencia vinculada a versiones; no inferir novedad.
M05.2: contraste bibliográfico reproducible.
M05.3: replay formal y vínculo exacto con enunciados.
M06: panel e informes. Main y motores congelados intactos.
