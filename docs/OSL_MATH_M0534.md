# M05.3.4 — Recorridos finitos y altura minimax alcanzada

## Checkpoint aprobado
Run 47982489795, job 147194879581, commit
14a6c19ec9f44e7fd314e604e694500a561117c0: build y replay PASS.
Los cinco objetivos auditados: p04_equivalence y p04_height_bridge
(propext, Quot.sound); least_threshold, minimaxHeight_spec y
p04_constructed_height (propext, Classical.choice, Quot.sound).
P04_CONSTRUCTED_HEIGHT_KERNEL_AND_AXIOMS_PASS.
Artifact 16132877167, 3983 bytes, digest declarado por GitHub
e880b1e539f417981f889379f797ca2ce2838e84ee516f6d103ea463163cf595.
Se inspeccionaron logs, no se descargaron los bytes del ZIP.
Doce teoremas aprobados en esta revisión.

## Ampliación
Commit 37a5d136499e7fcc77c82316a1e32a9408343533 incorpora WalkPeak,
una relación inductiva de recorridos finitos indexada por los extremos y
el máximo exacto de energía. nil representa un solo vértice; cons
agrega una arista en cualquier orientación. Los recorridos pueden repetir
vértices; para un grafo no dirigido esto es la semántica habitual de
alcanzabilidad. No se formaliza aún eliminación de ciclos ni caminos simples.

Siete nuevos teoremas: cotas de extremos, concatenación, inversión,
recorrido a alcanzabilidad, alcanzabilidad a recorrido, equivalencia y
realización del mínimo por un recorrido. Se conserva la conectividad
explícita y el mínimo global alcanzado de P04; no se demuestra que las
condiciones equivalentes sean universales. No se declara novedad.
Commit 36e381a0fa2bdae6059bb8e020060d7ac1169a1f amplía a siete
objetivos acumulados de auditoría de axiomas. La ampliación requiere CI.

## Siguiente
Comprobar compilación y replay de los siete objetivos. Incorporar
certificados con alcance explícito al catálogo; distinguir aceptación
Lean, auditoría de artefactos y replay independiente Nanoda.
Perfil v1, main y motores congelados intactos.
