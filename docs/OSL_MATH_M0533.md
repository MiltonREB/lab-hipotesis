# M05.3.3 — Corrección de la construcción minimax

Run 47982298725, job 147194255682, commit
9e608f6f143732ba3a70bae87574a1191f51f5da: FAIL en Lake Build.
Los dos objetivos iniciales conservaron axiomas propext, Quot.sound.
La ampliación falló por táctica by_contra no disponible en Std y
por tres obligaciones de omega con Int.ofNat / Int.toNat.
Los mensajes sorryAx de los nuevos teoremas corresponden a la recuperación
de errores del elaborador; no se acepta ninguna de esas declaraciones.
El replay y la auditoría posterior quedaron SKIPPED.

Corrección en 14a6c19ec9f44e7fd314e604e694500a561117c0:
- sustituir by_contra por casos explícitos y eliminación de False;
- justificar no negatividad de las diferencias y aplicar Int.toNat_of_nonneg;
- hacer explícita la transferencia de la desigualdad natural a enteros.
No se cambia ningún enunciado, no se añade sorry, no se relaja la auditoría.
La corrección requiere nueva CI; no se declara PASS al redactar.

El certificado anterior, run 47982016126, sigue aprobado para los siete
teoremas de su revisión. No se extiende a la construcción minimax.
No iniciar una ampliación del enunciado hasta validar esta corrección.
Después: equivalencia con caminos finitos explícitos y vinculación a P04.
Main, perfil v1 y motores congelados intactos.
