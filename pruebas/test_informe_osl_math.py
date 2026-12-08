import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from lab.informe_osl_math import generar,texto_informe,html_informe,digest
from lab.registro_matematico import importar_m02,registrar
from lab.biblioteca_matematica import registros
from lab.adaptador_lean import MODEL,ROLES


class TestInforme(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"math.sqlite"
        importar_m02(self.db)

    def test_inventario(self):
        r=generar(self.db)
        self.assertEqual(r["metricas"]["proposiciones"],5)
        self.assertEqual(r["metricas"]["verificadas_computacionalmente"],4)
        self.assertEqual(r["metricas"]["originalidad_confirmada"],0)
        self.assertEqual(r["metricas_grafo"]["nodos"],22)
        self.assertEqual(r["metricas_grafo"]["aristas"],21)
        self.assertEqual(r["metricas_certificados"]["teoremas_en_certificados"],19)
        self.assertEqual(r["metricas_certificados"]["objetivos_auditados"],7)
        self.assertEqual(r["metricas_certificados"]["replays_nuevos"],0)

    def test_texto_y_alcance(self):
        r=generar(self.db)
        t=texto_informe(r)
        for item in ("F40-N68","F40-CD01","F40-CD05","F05-EQUIVALENCIA",
                     "F40-CD01-SUBOPTIMO","PENDIENTE_REVISION","LEAN_CI_PASS_ALCANCE_DECLARADO",
                     "PASS_HISTORICO_DOCUMENTADO","NO_EJECUTADO","Classical.choice",
                     "NO_EVALUADA","EXTERNA","SHA-256 informe JSON"):
            self.assertIn(item,t)
        self.assertIn("no equivale a revisión por pares",t)

    def test_determinismo(self):
        before=self.db.read_bytes()
        r=generar(self.db)
        self.assertEqual(r,generar(self.db,expected_head=r["registry_head"]))
        self.assertEqual(before,self.db.read_bytes())
        h=r.pop("sha256_informe")
        self.assertEqual(h,digest(r))
        with self.assertRaises(ValueError): generar(self.db,expected_head="0"*64)

    def test_exclusion(self):
        p=registros()[3]
        registrar(self.db,p["id"],"M02",p,{"reference":"other","sha256":None})
        r=generar(self.db)
        self.assertEqual(r["metricas"]["proposiciones"],4)
        self.assertEqual(r["certificados"],[])
        self.assertIn("VINCULO_NO_CANONICO",texto_informe(r))

    def test_reporte_no_certificado(self):
        v={"modelo":MODEL,"source":{"repository":"example/repo","commit":"a"*40,
            "lean_version":"4.34.1"},"checker":{"name":"Nanoda","version":"0.4.32","commit":"b"*40},
            "targets":308,"declarations":9879,"exit_code":0,"axioms":["propext"],
            "hard_error":True,"artifacts":{role:{"sha256":"c"*64,"bytes":None} for role in ROLES}}
        registrar(self.db,"SYNTHETIC","LEAN",v,{"reference":"synthetic","sha256":None})
        r=generar(self.db)
        self.assertEqual(r["metricas_certificados"]["reportes_declarados"],1)
        self.assertEqual(r["metricas_certificados"]["teoremas_en_certificados"],19)
        self.assertIn("REPORTE_DECLARADO_NO_CERTIFICADO",texto_informe(r))

    def test_html_y_zip(self):
        r=generar(self.db)
        r["proposiciones"][0]["enunciado"]="<script>unsafe</script>"
        h=html_informe(r)
        self.assertNotIn("<script>",h)
        self.assertIn("&lt;script&gt;",h)
        self.assertIn("Content-Security-Policy",h)
        path=Path(self.tmp.name)/"bad.zip"
        path.write_bytes(b"bad")
        with self.assertRaises(ValueError): generar(self.db,paquete=path)

    def test_cli_integrada(self):
        dest=Path(self.tmp.name)/"panel"
        cmd=[sys.executable,"-m","herramientas.panel_osl_math","--db",str(self.db),
             "--output",str(dest),"--grafo","--certificados","--informe"]
        p=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",timeout=90)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(len(list(dest.iterdir())),9)
        def read(n): return json.loads((dest/n).read_text(encoding="utf-8"))
        r=read("informe.json")
        self.assertEqual(r,generar(self.db))
        self.assertEqual(r["sha256_panel"],read("panel.json")["sha256_panel"])
        self.assertEqual(r["sha256_grafo"],read("grafo.json")["sha256_grafo"])
        self.assertEqual(r["sha256_explorador"],read("certificados.json")["sha256_explorador"])
        self.assertEqual((dest/"informe.txt").read_text(encoding="utf-8"),texto_informe(r))
        self.assertIn('href="informe.html"',(dest/"index.html").read_text(encoding="utf-8"))


if __name__=="__main__": unittest.main()
