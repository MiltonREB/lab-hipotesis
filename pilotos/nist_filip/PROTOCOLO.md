# NIST Filip 01 — diseño anterior al ajuste
82 observaciones publicadas, grado 10 certificado (11 parámetros).
Fuente: https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Filip.dat
Base 9f8d7c543e85bd615620def967ca2f6e69235a2b; RC1 intacto.
Hipótesis grado 10 vs grado 5; alternativas vinculantes 7 y 12;
grado 16 diagnóstico descriptivo de complejidad, no decisión vinculante.
Base Chebyshev fija en [-9,-3], ajuste SVD NumPy sólo con 49 filas.
33 reservadas; semilla 2026, 10% RMSE, factor T03 1, 2000 bootstrap,
5 particiones, sensibilidad O03, separación de sello 61 s.
Comparación de tabla completa DESPUÉS de evaluación predictiva:
SSE error relativo <=1e-7, coeficientes monomiales <=1e-5 frente a NIST.
Contraste de condicionamiento y rango con Vandermonde cruda; no es
benchmark de velocidad. Comparaciones exploratorias por filas.
No se declara incertidumbre de instrumento ni holdout externo.
No inventar T10; no usar error residual como incertidumbre instrumental.
No cambiar criterios tras resultados; conservar todo incluso fallo.
NIST certifica valores de referencia, no OSL.
Auditoría descriptiva ThermoML previa run 48104498755 SUCCESS.
