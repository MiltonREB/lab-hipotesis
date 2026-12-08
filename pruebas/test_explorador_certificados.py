import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from lab.explorador_certificados import explorar,html_certificados,digest
from lab.registro_matematico import importar_m02,registrar
from lab.biblioteca_matematica import registros
from lab.adaptador_lean import MODEL,ROLES


class TestExplorador(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"math.sqlite"
        importar_m02(self.db)

    def test_certificado(self):
        r=explorar(self.db)
        self.assertEqual(r["metricas"],{"certificados_vinculados":1,
          "teoremas_en_certificados":19,"objetivos_auditados":7,
          "reportes_declarados":0,"paquetes_reverificados":0,"replays_nuevos":0})
        c=r["certificados"][0]
        self.assertEqual(c["integridad"]["estado"],"PASS_HISTORICO_DOCUMENTADO")
        self.assertEqual(c["nanoda"],"NO_EJECUTADO")
        self.assertEqual(len(c["archivos"]),6)
        self.assertTrue(all(t["politica"]=="COMPATIBLE" for t in c["objetivos"]))
        self.assertEqual(sum("Classical.choice" in t["axiomas"] for t in c["objetivos"]),4)

    def test_reporte_no_promovido(self):
        report={"modelo":MODEL,"source":{"repository":"example/repo","commit":"a"*40,
                "lean_version":"4.34.1"},"checker":{"name":"Nanoda","version":"0.4.32","commit":"b"*40},
                "targets":308,"declarations":9879,"exit_code":0,"axioms":["propext"],
                "hard_error":True,"artifacts":{role:{"sha256":"c"*64,"bytes":None} for role in ROLES}}
        source={"reference":"synthetic report","sha256":None}
        registrar(self.db,"REPORT","LEAN",report,source)
        report["axioms"]=["sorryAx"]
        registrar(self.db,"REPORT","LEAN",report,source)
        r=explorar(self.db)
        self.assertEqual(r["metricas"]["certificados_vinculados"],1)
        self.assertEqual(r["metricas"]["reportes_declarados"],2)
        a,b=r["reportes_lean"]
        self.assertFalse(a["vigente"])
        self.assertTrue(b["vigente"])
        self.assertEqual(a["resultado"]["politica_declarada"],"COMPATIBLE")
        self.assertEqual(b["resultado"]["politica_declarada"],"NO_COMPATIBLE")
        self.assertEqual(a["resultado"]["demostracion_formal"],"NO_VERIFICADA_POR_OSL")
        self.assertEqual(a["resultado"]["integridad_artefactos"],"PARCIAL")
        self.assertEqual(a["clasificacion"],"REPORTE_DECLARADO_NO_CERTIFICADO")

    def test_exclusion(self):
        r=registros()[3]
        registrar(self.db,r["id"],"M02",r,{"reference":"other","sha256":None})
        self.assertEqual(explorar(self.db)["certificados"],[])

    def test_determinismo(self):
        before=self.db.read_bytes()
        r=explorar(self.db)
        self.assertEqual(r,explorar(self.db,expected_head=r["registry_head"]))
        self.assertEqual(self.db.read_bytes(),before)
        h=r.pop("sha256_explorador")
        self.assertEqual(h,digest(r))
        with self.assertRaises(ValueError): explorar(self.db,expected_head="0"*64)

    def test_html(self):
        r=explorar(self.db)
        r["certificados"][0]["enunciado"]="<script>unsafe</script>"
        h=html_certificados(r)
        self.assertNotIn("<script>",h)
        self.assertIn("&lt;script&gt;",h)
        self.assertIn("Content-Security-Policy",h)
        self.assertIn("minimaxHeight_attained_walk",h)
        self.assertIn("NO_EJECUTADO",h)
        self.assertIn("replay.log",h)

    def test_zip_invalido(self):
        path=Path(self.tmp.name)/"bad.zip"
        path.write_bytes(b"invalid")
        with self.assertRaises(ValueError): explorar(self.db,paquete=path)

    def test_cli(self):
        dest=Path(self.tmp.name)/"panel"
        r=subprocess.run([sys.executable,"-m","herramientas.panel_osl_math",
                "--db",str(self.db),"--output",str(dest),"--grafo","--certificados"],
                capture_output=True,text=True,encoding="utf-8",timeout=60)
        self.assertEqual(r.returncode,0,r.stderr)
        p=json.loads((dest/"panel.json").read_text(encoding="utf-8"))
        c=json.loads((dest/"certificados.json").read_text(encoding="utf-8"))
        g=json.loads((dest/"grafo.json").read_text(encoding="utf-8"))
        self.assertEqual(p["sha256_panel"],c["sha256_panel"])
        self.assertEqual(p["sha256_panel"],g["sha256_panel"])
        self.assertEqual(c,explorar(self.db))
        self.assertIn('href="certificados.html"',(dest/"index.html").read_text(encoding="utf-8"))


if __name__=="__main__": unittest.main()
