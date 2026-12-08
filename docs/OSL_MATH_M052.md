# M05.2 — Revisión bibliográfica preliminar

Fecha: 2026-12-08. Consultas y fuentes en datos/bibliografia/m052_revision.json.
Se distingue N=2n (posiciones PRDU) de n (cardinalidad por conjunto en
Erdős). White, Acta Arithmetica 208 (2023), 235–255, DOI
10.4064/aa220728-7-6, establece una cota asintótica; no determina M(34).
Nishimura, Algorithms 11 (2018), 52, DOI 10.3390/a11040052, secciones
2.1–2.2, establece el marco de token jumping y caminos de reconfiguración.
Zhou y Wong, arXiv:0901.3999, resumen, describe árboles de componentes
de subniveles de energía. No se identificó el enunciado exacto P04.
OEIS A393584 y página principal Erdős #36 no accesibles en esta consulta.
No se establece prioridad científica para ninguna proposición.

## Fortalecimiento P02
Una fuente pública no revisada (Botnet, tema Erdős minimum overlap,
entrada n=14) ofrece A={1,2,3,4,5,6,10,16,23,24,25,26,27,28}.
Se recalcularon los 196 pares en JavaScript: máximo 6; máscara 264274495.
El testigo M02 de energía 7 tiene mínimo local estricto por intercambio.
Por tanto existe un mínimo local estricto no global en N28.
No se usa ni se valida la afirmación de optimalidad de la fuente externa.
No se atribuye su construcción a PRDU ni se declara originalidad.
El módulo reproduce el contraste y lo vincula al digest del evento M02.
El resultado derivado es una proyección, no un nuevo evento SQLite.

## Reproducción
python -m unittest pruebas.test_revision_bibliografica -v
from lab.revision_bibliografica import revisar
r = revisar("registro.sqlite")

Cuatro grupos de pruebas: testigo externo con oráculo de pares,
vínculo y determinismo, exclusión por referencia alterada, ancla externa.
CI pendiente al redactar. El perfil v1 y M05.1 no se modifican.
La revisión es preliminar; no prueba que no existan antecedentes.
Siguiente: M05.3 revisión matemática explícita de P04 y preparación
de una formalización Lean independiente, sin certificar el núcleo NTT.
