# M04.5 — Auditoría de artefactos NTT

Referencia inspeccionada: MiltonREB/https-github.com-MiltonREB-prdu-ntt-verifier,
rama release/prl06-unified, commit 998c2d34bfc96784cf160287534b7e1ad0fa2a3d.
Documentos sdk/README.md, sdk/python/README.md, prl/PRL06_PROTOCOL.md y
sdk/python/tests/test_engine.py. El SDK devuelve la correlación lineal
de x con 1-x, en orden de retardos -(L-1)..L-1, incluidos el cero y
los dos extremos. Entrada: bytes 0/1, longitud par balanceada.
Salida: exactamente 2L-1 uint32 little-endian.

OSL no instala, importa, ejecuta ni redistribuye el motor privado.
El verificador independiente compara cada coeficiente por operaciones de
bits exactas; los tests generan la referencia por doble recorrido directo
de pares. Un solo desacuerdo produce FAIL; el máximo, la suma y el hash
no bastan para certificar todos los coeficientes.

## Reproducción
python -m unittest pruebas.test_adaptador_ntt -v

from lab.adaptador_ntt import verificar_archivos
r = verificar_archivos("entrada.bin","salida.u32le")

Se programaron siete grupos de tests, incluyendo 17576 entradas balanceadas
de longitud 2,4,...,16 con 518992 coeficientes de referencia, más casos
aleatorios hasta 512, un caso límite de 4096, validación de endian,
formato, hashes y errores. Los recuentos combinatorios se verificaron
independientemente antes de cerrar el commit; los resultados de los tests
quedan condicionados a CI. No se han recuperado artefactos binarios
reales de una corrida PRL-06 para validar con este adaptador.

## Rendimiento
comparar_par exige la misma entrada y configuracion declarada,
tiempos positivos enteros en ns y las dos salidas exactas. Si alguna
falla, no emite aceleracion. La razon es t_ref/t_candidato y la reduccion
es 100*(t_ref-t_candidato)/t_ref. No verifica el entorno ni demuestra
superioridad estadistica; los tiempos de las pruebas son sinteticos.
El protocolo de campaña PRL-06 permanece separado e intacto.

## Alcance
El SDK admite hasta 2^22 posiciones; el auditor piloto solo verifica
completamente hasta 4096. Entradas superiores se rechazan, no se marcan
PASS parcial. Los hashes son de identidad de bytes, no autenticación de
productor. No se modifica main ni el motor congelado. La conexión nativa,
la auditoría de campañas completas, los artefactos reales y el
registro persistente M02 quedan pendientes. No se altera C10/licencia.
Siguiente: M04.6 PRDU-Q, con un contrato independiente de simulación
matemática y separación expresa de ejecución física cuántica.
