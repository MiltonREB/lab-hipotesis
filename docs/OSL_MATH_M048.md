# M04.8 — Registro matemático persistente

Registro local SQLite, separado del protocolo estadístico T01–T12.
Nueve contratos: M02, ERDOS, PACKING, NTT, Q, LEAN, EXCLUSION,
OPTIMO_DISCRETO y EXCLUSION_REGIONAL. No ejecuta motores externos.

## Semántica
Cada evento incluye id, tipo, evidencia, fuente declarada, relaciones a
digests de eventos anteriores, secuencia, versión, digest previo global,
digest de versión reemplazada y resultado derivado por el adaptador.
Una solicitud idéntica a la última versión es idempotente.
Un id conserva su tipo; una nueva versión puede cambiar evidencia o fuente
y no se presupone que su proposición sea idéntica. Las relaciones son
declaradas, no dependencias lógicas demostradas. Solo apuntan a eventos
anteriores, por tanto no pueden formar ciclos a nivel de versiones.

JSON canónico y SHA-256 por evento; SQLite BEGIN IMMEDIATE serializa las
escrituras. Antes de añadir un evento se audita toda la cadena y se
recalculan los resultados con los adaptadores instalados. Una lectura de
auditoría abre la base en modo solo lectura y usa un snapshot transaccional.
Un resultado FAIL válido se conserva; solicitudes inválidas se rechazan.
No se aceptan veredictos suministrados por un motor externo.

## Uso
python -m herramientas.registro_osl_math --db registro.sqlite iniciar
python -m herramientas.registro_osl_math --db registro.sqlite auditar
python -m herramientas.registro_osl_math --db registro.sqlite auditar --head DIGEST_EXTERNO
python -m herramientas.registro_osl_math --db registro.sqlite registrar solicitud.json

La inicialización reevalúa los cuatro registros M02. No crea un inventario
ficticio de descubrimientos de los otros motores. La referencia F0511n sigue
en datos/formal/f0511n_referencia.json: aún no es un manifest completo LEAN.
El piloto no importa automáticamente archivos privados ni los publica.

## Garantías y límites
La cadena no es una firma ni un servicio de sellado temporal. Un atacante
con control completo de la base puede reescribir evidencia válida y
recalcular la cadena, o truncar la cola. Conservar el head fuera de la
base permite detectar divergencias con ese checkpoint. No se autentica
productor, fuente, originalidad ni correspondencia semántica de enlaces.
Los adaptadores deben permanecer versionados y reproducibles: cambios en
su semántica pueden invalidar el replay de registros previos; se requiere
una política futura de migración/versionado de verificadores.
El tamaño de solicitud se limita a 2 MiB y de evento a 8 MiB.
Auditoría y escritura reevalúan todo el historial: costo acumulativo;
no es todavía un servicio multiusuario ni un almacén de grandes artefactos.
La base local puede contener evidencia privada. No subirla a GitHub.
No se modifican main ni motores congelados.

## Pruebas
python -m unittest pruebas.test_registro_matematico -v
Diez grupos: nueve contratos, idempotencia y versiones, dependencias,
inicialización M02, preservación de FAIL, rechazo de veredictos inyectados,
mutación con hash recalculado, truncamiento con ancla externa, entradas
inválidas y auditoría sin crear una base inexistente. CI pendiente al
registrar esta nota.

## Continuidad
M04.9: congelar esquema y verificar CLI de extremo a extremo; inventariar
integraciones nativas pendientes y política de versionado de verificadores.
M05: revisión formal y bibliográfica por proposición, vincular enunciados
a artefactos y registrar incertidumbre. M06: panel científico.
No cerrar M04 globalmente hasta distinguir contratos aprobados de
integraciones nativas efectivamente reproducidas.
