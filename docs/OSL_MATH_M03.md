# M03 — Certificados discretos de exclusion (piloto)

Modelo: N par, exactamente N/2 unos, E=max de las correlaciones lineales con
signo entre unos y ceros. Compatible con la definicion F40, no con toda clase
de problemas combinatorios.

## Formato v1
JSON: version, n, h, hojas. Cada hoja declara prefijo binario p (posiciones
desde 0) y una regla BALANCE o CORRELACION (esta ultima incluye d entero
no nulo). Semantica: no existe completacion balanceada con E<=h.

- BALANCE: el numero de unos que faltan es negativo o mayor que la longitud
  libre. Se recalcula mediante el coeficiente binomial de completaciones.
- CORRELACION: se cuentan pares ya fijados 1/0 con diferencia d; si el
  conteo supera h, ninguna completacion puede disminuirlo.
- Cobertura: cada prefijo corresponde a un intervalo binario semiabierto;
  se ordenan intervalos y se exige que cubran [0,2^N) sin huecos ni
  solapamientos. Se comprueba tambien la suma de completaciones balanceadas.
- OPTIMO_EXACTO: ademas de verificar exclusion de E<=h, se exige un
  testigo balanceado de energia exactamente h+1.

El verificador de correlacion recorre el desplazamiento dado, mientras el
generador cuenta diferencias de pares. Ambos comparten la matematica del
problema; el oraculo de regresion enumera todas las combinaciones balanceadas
sin usar ninguno de los dos. No es una formalizacion Lean.

## Referencias independientes
N: 2,4,6,8,10,12,14,16.
E minima: 1,1,2,2,3,3,3,4.
Total de configuraciones enumeradas: 17576.
Testigos (mascaras LSB): 1,9,11,139,79,2199,14375,49711.
El piloto limita N a 20 y el numero de hojas a 1100000. No pretende
certificar N68 ni validar directamente los certificados historicos D37/D38.
Un certificado incompleto se rechaza, no se convierte en cota global.
No se adjudica originalidad.

## Reproduccion
python -m unittest pruebas.test_certificados_discretos -v

## Siguiente
M04: adaptadores versionados de solo lectura; preservar hashes y procedencia
de artefactos originales. Separar certificados parciales e incompatibles.
Incorporar formatos reales D37/D38 tras estudiar su especificacion,
sin copiar nucleos privados ni modificar main.
