# M07.1b — Puente de manifiesto, diseño y calibración
M07.1a replay oficial Filip 48109532575 SUCCESS: 5/5 modelos, 10
ajustes, 12/12 hashes, máximo error relativo RMSE 7.534891556490393e-14.
El veredicto histórico SENSIBLE no cambia.
M07.1b agrega lab/orquestador_manifiesto.py y 14 pruebas focalizadas.
API preparar(root,id,sha256_manifiesto,modelo,presupuesto) y
ejecutar_desde_manifiesto(...,sha256_plan). El llamante local de confianza
debe conservar los anclajes externamente. No se acepta una ruta libre
dentro de la solicitud del motor. Lee un snapshot de bytes del manifiesto
y CSV, comprueba hashes, IDs, particiones enteras disjuntas exhaustivas,
unidades, cabeceras y límites. Sólo convierte las celdas de calibración
necesarias para construir la matriz. Familias permitidas: lineal con
intercepto opcional y Chebyshev univariado de grado 0..32 con dominio fijo.
El plan liga ambos hashes, la partición, modelo, unidades, presupuesto
y hash de solicitud. No entrega valores reservados al motor.
La ejecución vuelve a preparar y verifica el ancla de plan antes de ajustar.
No es un sello de anterioridad, no demuestra cegamiento ni autentica
origen. No valida semánticamente valores reservados; la evaluación
científica completa continúa en el evaluador de OSL. No sandbox OS;
raíz local de confianza, no defensa ante adversario con acceso concurrente
al sistema de archivos. No altera protocolo histórico ni código congelado.
Ajuste no lineal, Statsmodels, política de procesos y motores PRDU pendientes.
