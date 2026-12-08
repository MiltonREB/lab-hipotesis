# M07.1d — Diagnósticos estadísticos OLS
Base fbb10e0, regresión 48111357853 PASS 510/510 Python 3.10 y 3.12
(cobertura 90.3% y 90.6%). Replay 48111357731 PASS: Filip 5/5,
Chwirut1 3/3, Misra1a 2/2; 20 ajustes, máximos errores relativos
8.70933174655632e-15, 2.8693784938466127e-8, 5.569258350315301e-7.
Se conservan los veredictos históricos.

Nueva operación diagnostico_lineal: Statsmodels OLS QR, sólo calibración.
Koenker-Breusch-Pagan (requiere intercepto explícito, muestra suficiente
y segundo ajuste presupuestado), Jarque-Bera, VIF por Gram de predictores
centrados, distancia Cook y leverage mediante QR, errores estándar HC3.
Durbin-Watson descriptivo sólo si el orden se declara explícitamente;
no se infiere orden temporal de una fila CSV. No hay prueba de
independencia de las series. Residuos degenerados, muestra insuficiente,
ausencia de intercepto y leverage unitario tienen estados explícitos.
Los p-valores son exploratorios, sin corrección de comparaciones múltiples.
No rechazar una hipótesis nula no demuestra su cumplimiento.
No se eliminan observaciones por sus residuos ni se modifican veredictos.
n-p>=5, |a| y |y|<=1e12, condición <=1e8; tiempo cooperativo.
Statsmodels opcional; CI dedicada instala 0.14.6.
Manifiesto/plan liga además la declaración de orden; no temporalidad
del preregistro ni autenticación de origen. Sólo diagnóstico lineal,
no inferencia de modelos no lineales todavía.
13 pruebas nuevas. Replay de Filip con cinco modelos previsto por separado.
No modifica protocolo T01–T12, RC1, main ni motores PRDU.
