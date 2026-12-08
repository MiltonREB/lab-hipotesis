import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from lab.panel_osl_math import construir,html_panel
from lab.registro_matematico import importar_m02,registrar,auditar
from lab.biblioteca_matematica import registros


class TestPanelOSLMath(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"math.sqlite"
        importar_m02(self.db)

    def test_metricas(self):
        p=construir(self.db)
        self.assertEqual(p["metricas"]["proposiciones"],5)
        self.assertEqual(p["metricas"]["verificadas_computacionalmente"],4)
        self.assertEqual(p["metricas"]["certificados_lean_vinculados"],1)
        self.assertEqual(p["metricas"]["originalidad_confirmada"],0)
        self.assertEqual(p["metricas"]["registros"],4)
        self.assertEqual(p["metricas"]["eventos"],4)
        q=next(x for x in p["proposiciones"] if x["id"]=="F05-EQUIVALENCIA")
        self.assertEqual(q["validez"],"PENDIENTE_REVISION")
        self.assertEqual(q["certificado_formal"]["estado_formal"],"LEAN_CI_PASS_ALCANCE_DECLARADO")
        self.assertEqual(q["certificado_formal"]["nanoda"],"NO_EJECUTADO")
        self.assertTrue(p["pendientes"])

    def test_determinismo_y_solo_lectura(self):
        before=self.db.read_bytes()
        p=construir(self.db)
        self.assertEqual(p,construir(self.db,expected_head=p["registry_head"]))
        self.assertEqual(self.db.read_bytes(),before)
        digest=p.pop("sha256_panel")
        self.assertEqual(digest,hashlib.sha256(json.dumps(p,sort_keys=True,
           separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()).hexdigest())
        with self.assertRaises(ValueError): construir(self.db,expected_head="0"*64)

    def test_exclusiones(self):
        r=registros()[3]
        registrar(self.db,r["id"],"M02",r,{"reference":"other","sha256":None})
        p=construir(self.db)
        self.assertEqual(p["metricas"]["proposiciones"],4)
        self.assertEqual(p["metricas"]["certificados_lean_vinculados"],0)
        self.assertIn({"id":r["id"],"motivo":"VINCULO_NO_CANONICO"},p["excluidas"])

    def test_html(self):
        p=construir(self.db)
        p["proposiciones"][0]["enunciado"]='<script>alert("x")</script>'
        h=html_panel(p)
        self.assertNotIn("<script>",h)
        self.assertIn("&lt;script&gt;",h)
        self.assertIn("Content-Security-Policy",h)
        self.assertIn("NO_EJECUTADO",h)
        self.assertIn("F40-CD01-SUBOPTIMO",h)
        self.assertIn("Obligaciones pendientes",h)

    def test_invalid_zip(self):
        p=Path(self.tmp.name)/"bad.zip"
        p.write_bytes(b"invalid")
        with self.assertRaises(ValueError): construir(self.db,paquete=p)

    def test_cli(self):
        dest=Path(self.tmp.name)/"panel"
        cmd=[sys.executable,"-m","herramientas.panel_osl_math","--db",str(self.db),
             "--output",str(dest)]
        r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",timeout=60)
        self.assertEqual(r.returncode,0,r.stderr)
        p=json.loads((dest/"panel.json").read_text(encoding="utf-8"))
        self.assertEqual(p["sha256_panel"],json.loads(r.stdout)["sha256_panel"])
        self.assertEqual(p,construir(self.db))
        self.assertIn("Biblioteca científica matemática",(dest/"index.html").read_text(encoding="utf-8"))
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
        self.assertNotEqual(r.returncode,0)


if __name__=="__main__": unittest.main()
