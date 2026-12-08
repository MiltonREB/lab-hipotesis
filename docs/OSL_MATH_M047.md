# M04.7 — Evidencia formal Lean 4 / Nanoda

El adaptador verifica un contrato normalizado formal-replay-evidence-v1.
Exige revisiones de fuente y verificador, inventario de objetivos, conteo de
declaraciones, codigo de salida, politica de axiomas, cinco roles de artefactos
(export, config, checker, log, inventory), SHA-256 y tamanos si se conocen.
Rutas locales suministradas explicitamente por el operador, nunca desde el
manifest. Lectura limitada a 256 MiB por artefacto; manifest 1 MiB.
Solo propext, Quot.sound y Classical.choice permitidos en esta politica
propuesta. Una lista declarada no sustituye la inspeccion real de dependencias.

## Estados independientes
- Integridad: PARCIAL si faltan artefactos, FAIL si hay discrepancia, PASS
  exclusivamente si coinciden todos los bytes declarados.
- Politica declarada: compatible solo si exit_code=0, hard_error=true,
  axiomas declarados permitidos. No es una auditoria de logs o dependencias.
- Demostracion formal: NO_VERIFICADA_POR_OSL incluso si los anteriores pasan.
- Replay: NO_EJECUTADO. Autenticidad y vinculo al enunciado: NO_VERIFICADOS.
No ejecuta programas externos ni codigo Lean; no presupone formato nativo.

## Fuente historica real
Se inspeccionaron JOINT_REPLAY_308.md, PRL06_PROOF_MAP.md y
F057B_FINAL_CONSOLIDATION.json del commit NTT
8f06e7224ea25d1fe7ec2ed06e11dbfe42960e4c.
datos/formal/f0511n_referencia.json conserva una referencia documental,
no un manifest de replay completo. El informe F05.11n registra 308 objetivos
del inventario, 9879 declaraciones, 5.42 s, 54652 KiB, salida 0.
Los artefactos permanecen externos; no se verificaron sus bytes ni se
repitio el replay en esta etapa. El inventario incluye definiciones.
El baseline de cuatro puertas sigue 289/308 en ese documento; A09-A12
parciales, R31-R33 y C10 abiertos. No se declara certificacion del binario.

## Pruebas y uso
python -m unittest pruebas.test_adaptador_lean -v

from lab.adaptador_lean import leer_manifest, verificar
m = leer_manifest("manifest.json")
r = verificar(m, {"export":"export.txt","log":"replay.log"})

Siete grupos unittest usan artefactos sinteticos; comprueban alteraciones,
ausencias, esquema, axiomas no autorizados, codigos de salida y que ni
un PASS de integridad pueda promover por si solo una prueba formal.
CI pendiente al registrar esta nota.

## Continuidad
M04.8: persistencia comun, procedencia, referencias y enlaces a evidencia;
no elevar resultados historicos ni contratos a integraciones nativas.
M05: enlace exacto entre declaraciones y enunciados, replay aislado con
herramientas fijadas por hash, auditoria efectiva de axiomas y contraste
bibliografico. M06: panel cientifico.
Main, nucleos privados y politicas de distribucion intactos.
