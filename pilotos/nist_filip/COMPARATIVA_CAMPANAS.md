# Comparativa de campañas externas OSL — 8 diciembre 2026

Commit evaluado: 0fd2d9d92b6379ca16ba6a789efe5d908977b1d2.
RC1 histórico 03970c2c8128bb5f6a9c17610b8b4fdaff86a877.
Regresión 48105236209 SUCCESS en Python 3.10 y 3.12: 472/472
casos en cada versión, cobertura 90.8% y 91.1%, cero fallos y errores.
Filip run 48105236514 SUCCESS. Artefacto 16188776255 de 43497 bytes,
SHA256 0bdb172a71bc73026a5e65a274ed0afd5f78e17f3ab85964bed4224f58be9fef,
CRC y 12/12 hashes internos comprobados localmente.

## Campañas

| Caso | N seleccionadas | Mejora RMSE reservado | T aprobadas | No aprobadas | Veredicto |
|---|---:|---:|---:|---|---|
| Chwirut1 | 214 | 20.72% | 10 | T03,T10 pendientes | NO_PRESENTADA |
| Norris | 36 | 24.95% | 10 | T07,T10 pendientes | NO_CORROBORADA |
| Pontius | 40 | 90.19% | 11 | T10 pendiente | PENDIENTE |
| Misra1a | 14 | 95.78% | 11 | T10 pendiente | PENDIENTE |
| ThermoML agua | 112 | 90.45% | 12 | ninguna | CORROBORADA_PROVISIONAL |
| Filip | 82 | 62.71% | 10 | T08 sensible,T10 pendiente | SENSIBLE |

1007 observaciones brutas, 498 seleccionadas (254 calibración, 170
reservadas, 74 externas), 20 modelos incluidos contrastes descriptivos.
64/72 controles T aprobados, 7 pendientes, 1 sensible, 0 FALLIDO.
1/6 hipótesis corroborada provisionalmente, sin certificación externa.
5/5 ajustes de referencia NIST con exactitud numérica satisfactoria.
No interpretar controles como casos independientes ni como tasa de
fiabilidad general; no se conoce sensibilidad/especificidad del protocolo.
La corroboración ThermoML tiene limitaciones: Baltasar 13/24 dentro de
U95, RMS residual/u 3.5922. O04 mide mejora relativa, no suficiencia
metrológica. Conservar veredicto histórico y su diagnóstico.

## Filip y contraste local independiente

SSE NIST 0.000795851382172941; cálculo 0.0007958513821729389;
error relativo 2.5884030283367876e-15; coeficientes máximo error relativo
6.213116806321623e-14. Condición monomios 1.7679630837784592e15,
Chebyshev 25.61577838585042. Monomios SVD predeterminado rango 10/11.
T08: semilla 6026 mejora -10.9031649189%, otras 4 alternativas positivas.
O01: grado 7 +39.235%, grado 12 -2.317%; T10 no declarada.
Se ejecutaron localmente 90 ajustes: 6 particiones x 5 grados x
3 métodos (NumPy 2.3.5 SVD, SciPy 1.17.0 GELSY, Statsmodels 0.14.6 QR).
Misma matriz Chebyshev, mismas filas, no se ajustó sobre reservado.
30 configuraciones comparadas entre métodos; 15 también contra
resultados oficiales (5 grados originales + 2 grados x 5 alternativas).
Máxima diferencia relativa RMSE entre métodos 2.909124066884259e-12;
máxima diferencia absoluta de predicción 1.4481749133210542e-12;
máximo error relativo RMSE frente al registro oficial 1.6587826948480412e-13.
Los tres métodos coinciden en la inversión de signo de la semilla 6026.
Comparación numérica local, no ensayo de velocidad ni comparación
integral de plataformas. Los archivos locales de resultados y código
se entregaron al usuario; esta nota registra sus cifras resumidas.

## Posicionamiento funcional, no ranking experimental
OSL integra contratos, particiones, preregistro, 12 pruebas, O01/O04,
veredicto y panel. NumPy/SciPy y Statsmodels proveen métodos de ajuste
y diagnósticos; R y Mathematica amplias funciones estadísticas, intervalos
y diagnósticos; JupyterLab entorno interactivo. Pueden implementar flujos
equivalentes con código, paquetes y procedimientos adicionales.
No afirmar que no puedan verificar hipótesis. No se ejecutaron R,
Mathematica ni JupyterLab como plataformas competidoras en esta campaña.
No medimos tiempos, costes, usabilidad ni tasas de falsos veredictos.
Fuentes de capacidades:
https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html
https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html
https://www.statsmodels.org/stable/diagnostic.html
https://stat.ethz.ch/R-manual/R-devel/library/stats/html/lm.html
https://reference.wolfram.com/language/ref/NonlinearModelFit.html
https://jupyterlab.readthedocs.io/en/stable/user/notebook.html

## Próximos controles
1. Incertidumbre externa y predicción: diagnóstico separado, prospectivo.
2. Estabilidad por bloques independientes (no sólo filas aleatorias).
3. Preregistro ligado a datos, código, modelos alternativos y publicación.
4. Importador universal, interfaz sin código, pruebas de usuario.
5. Comparación de extremo a extremo preespecificada con flujos R/Python,
   tiempo humano y máquina, pasos manuales, errores sembrados, replicación.
No modificar RC1 ni main. No declarar una nueva versión certificada.
