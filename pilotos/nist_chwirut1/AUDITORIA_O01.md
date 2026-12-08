# Auditoría del piloto NIST y corrección candidata O01

RC1 inalterado: 03970c2c8128bb5f6a9c17610b8b4fdaff86a877.
Piloto original: 07d173485dde6a9ad08bf0f488f28d81bfac3eb5.
Run 48097589215 SUCCESS (ejecución, no corroboración científica).
Artefacto 16182394402, 39622 bytes, SHA-256
b44ca9d629627ea00a28d0c579c4019a58c8263df0ec65619415c971e415e000.
Auditoría local: CRC correcto y 12/12 hashes internos.
Fuente NIST Chwirut1.dat SHA-256
d9a055dfe5af71a8754c00f073ef00f8fed2e3fd1c6fd20cea8fd62d7cc3ed84.
214 observaciones, 128 calibración/86 reservado, semilla 2026.
Veredicto NO_PRESENTADA: T03 y T10 pendientes, 10 aprobadas.
T03: delta máximo 4.217 frente a umbral 4.339.
T10: no hay presupuesto de incertidumbre instrumental.
T07: +20.72%, IC 95% [6.80%,32.21%]; cinco particiones positivas.
O02/O03 ejecutadas, O04/O05 no requeridas, no son aprobaciones.
SSE ajuste completo 2384.4771393093515 vs referencia 2384.4771393.

## Defecto confirmado
RC1 lab/catalogo.py _o01_baseline_alternativo llama predecir con
valores_iniciales sin ajustar. O01 reportó error 10.314676932818607
y mejora 66.647%; el modelo offset ajustado sobre las mismas 128
observaciones tiene RMSE reservado 3.3604352972415072, frente a
3.440253000493128 de Chwirut: mejora relativa negativa (-2.38%).
No demuestra superioridad estadística del offset. También se comprobó
que all() se aplicaba sólo a resultados válidos, permitiendo ignorar
una alternativa inválida. O01 no cambió el veredicto original debido
a T03 y T10, pero afecta decisiones futuras.

Corrección candidata aislada: 49de5faa29bc37701c7255465db17f3bebe5877d.
Ajustar alternativas sólo con calibración, preservar parámetros fijos,
rechazar predicciones inválidas y exigir que todas las comparaciones
sean válidas y favorables. Mantener la escala chi2 del evaluador.
No modificar umbrales, partición, modelo ni incertidumbre del piloto.
Pruebas focalizadas: 3e096ba08b2b3d908bcbfb5fe36c655c5dc996b4.
El nuevo replay usa el mismo dataset identificado por SHA-256 y
no constituye una validación nueva independiente ni preregistro ciego.
No se modifica RC1 ni se declara una nueva versión aceptada.
La suite de inventario exacto RC1 debe ejecutarse en el commit RC1,
no en una rama que añade el piloto/corrección; las pruebas focalizadas
no sustituyen una futura aceptación integral del sucesor.
