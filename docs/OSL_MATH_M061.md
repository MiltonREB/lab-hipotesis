# M06.1 — Panel científico local

M05.3.6: run Python 47983232235 PASS, cinco grupos de pruebas.
Se añade una proyección de solo lectura sobre SQLite v1, el catálogo,
la revisión bibliográfica y el certificado P04. Se fija el head de la
primera lectura para las siguientes; cualquier cambio concurrente que
altere el head aborta la construcción. Se comprueban digests de las
proposiciones y de los eventos antes de unir las proyecciones.

## Uso
python -m herramientas.registro_osl_math --db registro.sqlite iniciar
python -m herramientas.panel_osl_math --db registro.sqlite --output panel_math

Opcional: --head DIGEST y --certificado RUTA_ZIP. Abrir panel_math/index.html
en el navegador. Se generan HTML sin JavaScript, recursos remotos ni
servidor y panel.json con digest de la proyección. El directorio debe ser
nuevo; no se sobreescriben exportaciones. La exportación no es atómica
como conjunto de archivos ni es una firma digital.

## Indicadores esperados del registro M02 completo
4 registros, 4 eventos, 5 proposiciones (una derivada), 4 verificadas
computacionalmente, 1 certificado Lean vinculado, 0 originalidad confirmada.
Se preserva el estado M05.1 de P04 y se muestra separadamente el certificado
posterior; los 19 teoremas auxiliares no cuentan como descubrimientos.
Se exponen exclusiones, otros identificadores, hipótesis, límites, fuentes,
huellas y pendientes. No se elevan resultados de otros contratos sin
enunciado canónico. El ZIP es opcional: sin él se muestra PASS histórico
documentado, no una verificación nueva de bytes.

## Validación
python -m unittest pruebas.test_panel_osl_math -v
Seis pruebas: métricas, determinismo y solo lectura, exclusiones,
escape HTML, rechazo de ZIP inválido, CLI de extremo a extremo.
CI pendiente al redactar. El perfil v1 permanece intacto.

## Privacidad y límites
El panel es local y puede contener datos de investigación privados:
revisar antes de compartir; no se publica automáticamente. No implementa
autenticación, servicio multiusuario, edición, búsqueda ni grafo interactivo.
Las obligaciones nativas M04 y el replay Nanoda permanecen abiertas.

## Siguiente
M06.2: visualización de relaciones tipadas por versión de evidencia,
distinguir relaciones declaradas de dependencias matemáticas demostradas.
M06.3: explorador de certificados. Main y motores congelados intactos.
