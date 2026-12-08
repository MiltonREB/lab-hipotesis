# O04: defecto de comparación externa detectado antes de la campaña ThermoML

RC1 y piloto histórico intactos. O01: regresión general 48099872650 PASS.
En O04, el código anterior comparaba la hipótesis ajustada con los
parámetros nominales del baseline. El dataset externo tampoco exigía
uso exclusivo, hash distinto, unidades compatibles o dominio.
La corrección candidata transmite los parámetros exactos del baseline
desde el evaluador al contexto y nunca ajusta sobre el holdout.
Rechaza ausencia de parámetros, reutilización de hash, unidades ausentes
o diferentes, dominio inválido, observaciones no finitas, menos de tres
observaciones y predicciones inválidas; conserva parámetros fijos.
Un baseline de error cero no produce victoria. Para chi2 se usa la
misma escala externa para ambos modelos.
Independencia DECLARADA_NO_CERTIFICADA: hashes distintos no excluyen
solapamientos parciales o fuentes de calibración compartidas.
Nueve pruebas focalizadas sintéticas, no datos ThermoML.
No cambia T03/T07/T10 ni los umbrales; O04 conserva comparación puntual.
Pendiente regresión integral del sucesor y revisión de resultados previos
que hayan usado O04 con parámetros libres.
