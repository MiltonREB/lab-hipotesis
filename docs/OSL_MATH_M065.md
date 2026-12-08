# M06.5 — Asistencia de investigación de solo lectura

Interfaz determinista Python/CLI para futuras herramientas de IA.
Consulta la proyección del informe, fija el head y verifica el digest
del grafo al recuperar relaciones. No llama a modelos de lenguaje,
no ejecuta motores, no escribe registros ni concede nuevos veredictos.
Cada respuesta contiene el head, SHA-256 del informe y digest propio.

## Uso
python -m herramientas.asistente_osl_math --db registro.sqlite resumen
python -m herramientas.asistente_osl_math --db registro.sqlite proposicion P04
python -m herramientas.asistente_osl_math --db registro.sqlite buscar "mínimo local"
python -m herramientas.asistente_osl_math --db registro.sqlite relaciones P04
python -m herramientas.asistente_osl_math --db registro.sqlite certificados
python -m herramientas.asistente_osl_math --db registro.sqlite pendientes

Los alias P01–P05 corresponden a los cinco enunciados de la biblioteca
inicial. También se admiten identificadores canónicos. Relaciones acepta
además identificadores de nodo exactos. Búsqueda léxica por coincidencia
de tokens, no semántica, con normalización de acentos. --limite (1–50)
acota resultados de búsqueda/aristas; no pagina el informe completo.
--head y --certificado permiten fijar el ancla y comprobar el ZIP.
SIN_COINCIDENCIA no demuestra inexistencia de evidencia externa.
Las relaciones declaradas no se interpretan como implicaciones.
El JSON puede contener datos privados: revisar antes de transmitir a IA.

## Validación
python -m unittest pruebas.test_asistente_osl_math -v
Ocho grupos: resumen, proposiciones, búsqueda, abstención, relaciones,
exclusión, determinismo/ancla y CLI. M06.4 CI 48067470696 inicialmente
en ejecución; confirmar también su resultado. M06.5 no es una
integración LLM ni un agente autónomo. No implementa autenticación,
API HTTP, chat web ni generación de hipótesis.

## Siguiente
M06.6: auditoría integral de archivos y contratos, reproducción de
exportaciones, preservación de evidencia y congelación del candidato.
Mantener abiertos M04 nativo, originalidad y Nanoda independiente.
Main, perfil v1 y motores originales intactos.
