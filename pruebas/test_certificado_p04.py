import tempfile
import unittest
from pathlib import Path
from lab.certificado_p04 import consultar, referencia, verificar_paquete, _blob
from lab.registro_matematico import importar_m02, registrar
from lab.biblioteca_matematica import registros


class TestCertificadoP04(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"math.sqlite"

    def test_referencia(self):
        r=referencia()
        self.assertEqual(r["theorems"],19)
        self.assertEqual(len(r["targets"]),7)
        self.assertEqual(len(r["files"]),6)
        self.assertTrue(all(set(a)<={"propext","Quot.sound","Classical.choice"}
                            for a in r["targets"].values()))

    def test_vinculo(self):
        importar_m02(self.db)
        c=consultar(self.db)
        p=c["certificados"][0]
        self.assertEqual(p["id"],"F05-EQUIVALENCIA")
        self.assertEqual(p["estado_formal"],"LEAN_CI_PASS_ALCANCE_DECLARADO")
        self.assertEqual(p["integridad"]["estado"],"PASS_HISTORICO_DOCUMENTADO")
        self.assertEqual(p["nanoda"],"NO_EJECUTADO")
        self.assertEqual(p["novedad"],"NO_EVALUADA")
        self.assertEqual(c,consultar(self.db,expected_head=c["registry_head"]))

    def test_origen_alterado(self):
        importar_m02(self.db)
        p=registros()[3]
        registrar(self.db,p["id"],"M02",p,{"reference":"other","sha256":None})
        self.assertEqual(consultar(self.db)["certificados"],[])

    def test_zip_invalido(self):
        p=Path(self.tmp.name)/"evidence.zip"
        for b in (b"",b"x"*4893,b"x"*4894):
            p.write_bytes(b)
            with self.assertRaises(ValueError): verificar_paquete(p)

    def test_ancla(self):
        importar_m02(self.db)
        with self.assertRaises(ValueError):
            consultar(self.db,expected_head="0"*64)


if __name__=="__main__": unittest.main()
