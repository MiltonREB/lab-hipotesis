# ThermoML agua 01: diseño retrospectivo antes del ajuste
Preflight 48101696604 SUCCESS, 29 pruebas focalizadas PASS.
XML original 621 filas de H2O, todas con U95 combinada del compilador.
ZIP fuente 16187142064 SHA256 65c2f1a908d697377612617dc83f3b181c15c91d578f641dcefee4813f454b1e comprobado localmente, CRC correcto, 3 hashes XML coincidentes.
Dominio rectangular elegido por compatibilidad de fuentes, no por residuos:
T 289.01–334 K, P 0.1–90 MPa. 38 Benedetto (23 cal/15 res),
24 Baltasar (O04), 50 Yebra (contraste descriptivo, no segunda O04).
509 filas excluidas conservadas en XML. Variables numeradas distintas en Yebra:
interpretar por metadatos, no por orden fijo. U95 se conserva y se usa
u=U95/1.96 bajo aproximacion normal (NIST TN1297 sec 4.3); factor real
no establecido. Sensibilidad descriptiva k=2. No es certificacion
metrologica; calibraciones compartidas posibles, especialmente Yebra.
Modelo lineal 3 parametros, cuadratico aditivo 5, cuadratico completo 6.
Ajuste minimos cuadrados no ponderados solo en calibracion Benedetto.
Semilla 2026, 60/40, 10% RMSE, T03 factor 1, 2000 bootstrap, 5 particiones,
61 s sello local. Datos publicos, no estudio ciego. T10 usa columna u.
O04 exige validacion externa y parametros calibrados, no reajuste.
Yebra no selecciona ni ajusta modelos. O04 positivo no certifica
independencia ni superioridad estadistica externa.
No es comparacion contra IAPWS ni nueva ecuacion fisica.
No se cambian umbrales despues de resultados. Mantener RC1 y main.
