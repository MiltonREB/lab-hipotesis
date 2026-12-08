# M05.3.2 — PASS formal inicial y construcción minimax

## Checkpoint aprobado
Run 47982016126, job 147193333896, commit
dda88128d05ff8d824e26edf320b8c10e759b1c4.
Lean 4.34.1, revision 5045d0056413266e57c625dcd7c365b10e377c52.
Build y replay PASS. Logs inspeccionados directamente:
OSLMath.p04_equivalence y OSLMath.p04_height_bridge dependen únicamente
de propext y Quot.sound. P04_KERNEL_AND_AXIOMS_PASS.
Artifact 16131249965 (2924 bytes), digest registrado por GitHub:
41c5acbcc8a563777d3a7dcba7f2a636e75a042987d97f831722cb979295e540.
No se descargaron ni verificaron sus bytes en esta etapa.
El bridge aprobado todavía presupone la caracterización de la altura.
No es replay Nanoda ni certificación de motores nativos.

## Ampliación
Commit 16710d2c9ac253ffe3ccd54beb94b35235041bc2 agrega cinco teoremas
(bounded_endpoints, least_nat, least_threshold, minimaxHeight_spec,
p04_constructed_height) y una definición no computable minimaxHeight.
La energía del extremo inicial acota inferiormente cualquier umbral
alcanzable; la existencia de un camino acotado da una cota superior.
Tras trasladar a naturales, la inducción produce el menor umbral.
Classical.choose selecciona el valor único; no es un algoritmo de búsqueda.
Se elimina la hipótesis externa hspec del bridge, reemplazada por un
teorema interno, bajo conectividad acotada y mínimo global alcanzado.
Falta todavía demostrar la correspondencia con caminos finitos
explícitos y su máximo de energía en la representación del grafo original.
La ampliación está pendiente de CI; no se atribuye el PASS previo a ella.
Commit 9e608f6f143732ba3a70bae87574a1191f51f5da audita los cinco objetivos
principales acumulados. Se conserva el primer fallo de configuración.

## Siguiente
Verificar ampliación, formalizar correspondencia de caminos y ligar los
resultados al catálogo de P04 por enunciado y versión. No declarar novedad.
Perfil v1, main y motores congelados intactos.
