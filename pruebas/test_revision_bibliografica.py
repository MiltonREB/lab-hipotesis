import tempfile
import unittest
from pathlib import Path
from collections import Counter
from lab.registro_matematico import importar_m02,registrar
from lab.biblioteca_matematica import registros
from lab.revision_bibliografica import revisar,comprobar_complemento,A14


class TestBibliografia(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"math.sqlite"

    def test_testigo_independiente(self):
        a=set(A14);b=set(range(1,29))-a
        self.assertEqual(len(a),14)
        c=Counter(i-j for i in a for j in b)
        self.assertEqual(sum(c.values()),196)
        self.assertEqual(max(c.values()),6)
        r=comprobar_complemento()
        self.assertEqual(r["mask_alternativa"],264274495)
        self.assertLess(r["energia_alternativa"],r["energia_local"])
        self.assertEqual(r["atribucion_alternativa"],"EXTERNA")
        self.assertEqual(r["optimalidad_alternativa"],"NO_EVALUADA")

    def test_overlay(self):
        importar_m02(self.db)
        r=revisar(self.db)
        self.assertEqual(len(r["revisiones"]),4)
        self.assertEqual(len(r["proposiciones_derivadas"]),1)
        self.assertEqual(r["originalidad_confirmada"],0)
        self.assertTrue(all(p["novedad"]=="NO_EVALUADA" for p in r["revisiones"]))
        self.assertEqual(r,revisar(self.db,r["registry_head"]))

    def test_no_promocion_fuente_alterada(self):
        importar_m02(self.db)
        p=registros()[1]
        registrar(self.db,p["id"],"M02",p,{"reference":"wrong","sha256":None})
        r=revisar(self.db)
        self.assertEqual(len(r["revisiones"]),3)
        self.assertEqual(r["proposiciones_derivadas"],[])

    def test_ancla(self):
        importar_m02(self.db)
        with self.assertRaises(ValueError): revisar(self.db,"0"*64)


if __name__=="__main__": unittest.main()
