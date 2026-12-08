import tempfile
import unittest
from pathlib import Path
from lab.proposiciones_matematicas import catalogar
from lab.registro_matematico import registrar, importar_m02, auditar
from lab.biblioteca_matematica import registros


class TestProposiciones(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"math.sqlite"

    def test_catalogo(self):
        events=importar_m02(self.db)
        s=catalogar(self.db)
        self.assertEqual(len(s["proposiciones"]),4)
        self.assertEqual(s["originalidad_confirmada"],0)
        self.assertEqual(s["pruebas_formales_osl"],0)
        self.assertEqual([p["validez"] for p in s["proposiciones"]],
                         ["VERIFICADO_COMPUTACIONAL"]*3+["PENDIENTE_REVISION"])
        self.assertEqual([p["evidencia"]["digest"] for p in s["proposiciones"]],
                         [e["digest"] for e in events])
        self.assertTrue(all(p["novedad"]=="NO_EVALUADA" for p in s["proposiciones"]))

    def test_alcance(self):
        importar_m02(self.db)
        p={v["id"]:v for v in catalogar(self.db)["proposiciones"]}
        self.assertEqual(p["F40-N68"]["alcance"],"EXISTENCIAL_N68")
        self.assertEqual(p["F40-CD01"]["alcance"],"EXISTENCIAL_N28")
        self.assertEqual(p["F40-CD05"]["alcance"],"PAR_FIJO_N30")
        self.assertEqual(p["F05-EQUIVALENCIA"]["alcance"],"GENERAL_CONDICIONAL")
        self.assertTrue(all(v["hipotesis"] and v["limites"] and v["cuantificadores"] for v in p.values()))

    def test_fuente_alterada(self):
        importar_m02(self.db)
        r=registros()[0]
        registrar(self.db,r["id"],"M02",r,{"reference":"otro origen","sha256":None})
        s=catalogar(self.db)
        self.assertEqual(len(s["proposiciones"]),3)
        self.assertIn({"id":"F40-N68","motivo":"VINCULO_NO_CANONICO"},s["excluidas"])

    def test_ausencias_y_controles(self):
        registrar(self.db,"CONTROL","NTT",{"input_hex":"0001","output_hex":"000000000000000001000000"},
                  {"reference":"synthetic","sha256":None})
        s=catalogar(self.db)
        self.assertEqual(s["proposiciones"],[])
        self.assertEqual(len(s["excluidas"]),4)
        self.assertEqual(s["otros_registros"],["CONTROL"])

    def test_digest_y_ancla(self):
        importar_m02(self.db)
        head=auditar(self.db)["head"]
        a=catalogar(self.db,head)
        self.assertEqual(a,catalogar(self.db,head))
        self.assertEqual(len({v["sha256_proposicion"] for v in a["proposiciones"]}),4)
        self.assertEqual(auditar(self.db)["head"],head)
        with self.assertRaises(ValueError): catalogar(self.db,"0"*64)


if __name__=="__main__": unittest.main()
