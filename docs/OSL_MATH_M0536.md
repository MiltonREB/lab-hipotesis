# M05.3.6 — Certificado P04 vinculado al catálogo

Run formal 47982685829 (commit 36e381a0fa2bdae6059bb8e020060d7ac1169a1f),
job 147195519051 y artefacto 16133836084: PASS. CI Python 47982685815 PASS.
Se inspeccionaron los logs de compilación y de replay. Se descargó el ZIP
real de 4893 bytes y se auditó independientemente mediante Python:
- SHA-256 coincide con el digest publicado por GitHub:
  6bb2cf665fd6c7d6c80c3c260563a134e575361cbcf1f93324024bfc49d2f42e.
- CRC sin errores, 7 entradas, 6/6 SHA-256 internos coincidentes.
- OSLMath.lean: 13045 bytes, SHA-256
  1cda11534ddc6f671f3d8a0ffa86cd934a7e084a0cc582f5a8140399f332e3ae;
  blob Git 3f9a6148e530e8bdd81a7ecadc437bad1630cf8f, verificado en revisión exacta.
- 19 declaraciones theorem, 7 objetivos con política de axiomas aprobada.
- Se releyó la prueba histórica THEOREM.md del ZIP F40 y se verificó SHA-256
  f32c57741ed7cfa08fb7e9dd2774fd5dce511c867b7f33cd24d1798a71f07343.

datos/formal/p04_certificado.json conserva la referencia fijada de la ejecución.
lab/certificado_p04.py proyecta el certificado sobre la versión canónica
auditada de P04, sin modificar registro, proyección M05.1 ni perfil v1.
Con el ZIP local verifica bytes, manifiesto, código y log; sin ZIP presenta
el resultado histórico documentado, no una nueva comprobación de integridad.
La referencia fijada no es una firma digital. El vínculo semántico se revisó
manualmente: la formalización exige mínimo global alcanzado, conectividad
acotada y recorridos no dirigidos, permite repeticiones. No hay prueba formal
de equivalencia de textos, eliminación de ciclos, ni derivación del mínimo
desde la finitud. No prueba universalmente A/B/C. Novedad no evaluada.
Nanoda independiente pendiente. El ZIP descargado se conserva como respaldo
local y en GitHub Actions (retención temporal), no se ha incorporado su binario
al repositorio. Los tests usan referencias y controles negativos; la auditoría
de bytes efectuada aquí es separada de las nuevas pruebas automatizadas.

## Uso
python -m unittest pruebas.test_certificado_p04 -v
from lab.certificado_p04 import consultar
r = consultar("registro.sqlite", "OSL_MATH_P04_evidence.zip")

## Continuidad
Verificar CI de los cinco grupos nuevos y avanzar M06.1 (panel unificado
de solo lectura: catálogo, bibliografía, proposiciones derivadas, certificados
y pendientes). No modificar main, motores congelados ni perfil v1.
