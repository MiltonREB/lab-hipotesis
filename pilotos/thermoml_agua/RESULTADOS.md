# ThermoML agua 01: resultados y auditoría posterior

Commit evaluado b0e5a9e3904fa8e4a9d42e60d606fc390bc6c8cb.
Run 48102449687 SUCCESS, CORROBORADA_PROVISIONAL, T01–T12 12/12,
O01 y O04 ejecutadas favorables, O02 y O05 NO_REQUERIDA, O03 estable.
Regresión 48102449515 SUCCESS: Python 3.10 y 3.12 472/472,
cobertura 90.8% y 91.1%, cero fallos/errores bajo cobertura.
Artefacto 16187042448, 71114 bytes, SHA256
0b35267f3e0c4cc1b317eb58a602b0000f528ce0f0dde377f8adc00c729d39a8.
Inspección local del ZIP: CRC correcto y 16/16 hashes internos.
Recalculo local independiente con coeficientes guardados y CSV:
| Fuente | n | RMSE m/s | RMS u m/s | RMS residual/u | sesgo m/s | dentro U95 |
|---|---:|---:|---:|---:|---:|---:|
| Benedetto reservado | 15 | 0.69939182344819 | 0.89468617325 | 0.7839027397065 | -0.26832788615 | 15/15 |
| Baltasar externo | 24 | 3.76437330328472 | 1.0345533186875 | 3.5922363693985 | 2.0840822443 | 13/24 |
| Yebra complementario | 50 | 0.82649211398167 | 1.6302517465031 | 0.5138953902545 | -0.12314232106 | 50/50 |

Mejora frente a lineal en reservado 90.4497%, IC bootstrap por filas
[88.1126%,93.0351%]. Cinco particiones alternativas positivas,
mínimo 88.08798%. O01 mejora puntual frente a aditivo 4.54049%.
O04 mejora puntual en Baltasar 38.1213%. Yebra mejora descriptiva
86.94398% frente a lineal (no segunda O04).
T10 usa incertidumbre RMS de las 38 filas de Benedetto 0.8934086067,
no exclusivamente de las 15 reservadas; 0.6993918234/0.8934086067
=0.7828353. En la auditoría descriptiva se usa sólo u de cada muestra.
T04 sello local válido 61.001 s, no publicado, no prospectivo/ciego.
No se afirma independencia metrológica ni superioridad frente a IAPWS.

## Hallazgo
O04 actualmente comprueba mejora relativa puntual, no compatibilidad
con incertidumbre experimental externa. 11/24 residuos Baltasar fuera
de U95 y RMS normalizado 3.5922: no se acredita precisión metrológica
externa completa. U95/1.96 aproximación normal; no incluye incertidumbre
de predicción del modelo, correlaciones ni incertidumbre de entradas.
La fracción dentro de U95 es descriptiva y no es una prueba de cobertura.
No ajustar de nuevo sobre Baltasar ni descartar filas por sus residuos.
No cambiar retrospectivamente T10/O04 ni el veredicto original.
Propuesta para protocolo posterior: diagnóstico externo de incertidumbre
por separado, explícito en informes; definir prospectivamente criterios
de aceptación, incertidumbre de predicción y dependencias de series.
Auditar T10 reservado exclusivamente, distinguir de escala de conjunto.
El código auditar_precision.py reproduce el diagnóstico desde el ZIP exacto.
No se declara aceptado un nuevo RC ni un descubrimiento físico original.
