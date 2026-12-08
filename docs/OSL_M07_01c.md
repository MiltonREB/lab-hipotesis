# M07.1c — Orquestador no lineal
Base 8032e0e, M07.1b focalizado y replay 48110421019 SUCCESS.
Cinco familias cerradas, parámetros positivos, x en [0,1e6], n<=20000.
TRF y Dogbox de SciPy sobre log-parámetros, mismos datos e iniciales,
Jacobiano analítico contrastado por diferencias finitas. Dos algoritmos
de una misma biblioteca: no independencia completa de implementación.
No prueba global. Condición del Jacobiano log <=1e8, optimalidad <=1e-6,
convergencia y ausencia de frontera activa. Comparación de parámetros
y predicciones rtol 1e-5, atol 1e-8. Hasta 2000 evaluaciones por ajuste.
Presupuesto temporal cooperativo comprobado en residual y Jacobiano;
no límite duro ni aislamiento. Sin SciPy se devuelve PENDIENTE_MOTOR.
Puente de manifiestos liga familia, parámetros iniciales, dominio,
unidades, partición y presupuesto. No acepta expresiones arbitrarias
ni datos reservados en la solicitud. Sin veredicto científico.
11 nuevos casos de prueba; replay de NIST separado pendiente.
No tocar RC1, main ni núcleos PRDU. Statsmodels e integración con
el evaluador científico pendientes.
