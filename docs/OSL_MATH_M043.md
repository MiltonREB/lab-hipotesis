# M04.3 — Contrato de solapamiento mínimo

El repositorio MiltonREB/prdu-erdos-engine figura en el listado de repositorios
pero no fue posible leer su README (404) y el listado de contenidos fue vacío.
Por tanto este contrato normalizado es una propuesta independiente, no un
importador probado del formato nativo de ese motor.

Modelo balanced-linear-signed-overlap-v1: N=2n, n unos y n ceros,
posicion 0 a la izquierda de la cadena, C(d)=#(i,j) con bit i=1,
bit j=0 e i-j=d, E=max C(d), para desplazamientos lineales no nulos.
No equivale a un objetivo circular. Limite N=4096, archivo JSON 65536 bytes.
Se verifica el balance y la energia exacta mediante desplazamientos de enteros
y bit_count. La suma de las 2(N-1) correlaciones debe ser n^2.

Campos JSON: modelo, N, bits, E, procedencia (motor, referencia, sha256).
El SHA de registro no autentica al productor. verificar_archivo_origen coteja
bytes contra el hash declarado, sin demostrar que el registro deriva del archivo.
Una cota superior no demuestra optimalidad ni novedad.

Pruebas locales ejecutadas: 5/5 unittest, incluyendo 1274 configuraciones
balanceadas exhaustivas N=2,4,6,8,10,12 contrastadas con conteo directo de pares.
Se comprobó también el testigo N68 de PRDU-D V2 del respaldo F40:
134/134 correlaciones, suma 1156, E=14, SHA256 original
a145e86457dc26ff25094b0de047ebd9c9534cbb22c0db7d28e774693c0ac6e4.
Digest del registro normalizado:
d20c8dee8e1291935a9834da93d84b7eacbf688324f1ec2d4800e044cd825d52.
No se atribuye ese testigo al repositorio Erdos inaccesible.

Reproducción: python -m unittest pruebas.test_adaptador_erdos -v
Uso Python: from lab.adaptador_erdos import importar; importar("testigo.json")

Pendiente: confirmar modelo, convenciones y formato real de PRDU Erdos,
recuperar artefactos nativos, integrar persistencia del catalogo M02.
Siguiente: M04.4 Packing, con contratos de factibilidad independientes.
No modificar main ni motores congelados.
