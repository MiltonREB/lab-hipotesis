import tempfile
import json
import subprocess
import sys
import unittest
from pathlib import Path
from lab.grafo_osl_math import construir_grafo,html_grafo,digest
from lab.registro_matematico import importar_m02,registrar
from lab.biblioteca_matematica import registros


class TestGrafo(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"registro.sqlite"
        self.events=importar_m02(self.db)

    def test_inventario(self):
        g=construir_grafo(self.db)
        self.assertEqual(g["metricas"]["nodos"],22)
        self.assertEqual(g["metricas"]["aristas"],21)
        self.assertEqual(g["metricas"]["por_tipo"]["OBJETIVO_FORMAL"],7)
        self.assertEqual(g["metricas"]["por_tipo"]["REFERENCIA"],4)
        self.assertEqual(g["metricas"]["dependencias_logicas_demostradas"],0)
        ids={n["id"] for n in g["nodos"]}
        self.assertEqual(len(ids),len(g["nodos"]))
        self.assertTrue(all(e["origen"] in ids and e["destino"] in ids for e in g["aristas"]))

    def test_versiones_y_relaciones(self):
        r=registros()[0]
        old=self.events[0]
        new=registrar(self.db,r["id"],"M02",r,
             {"reference":r["fuente"],"sha256":r["sha256_fuente"]},
             [{"relation":"DEPENDE_DE","digest":self.events[1]["digest"]}])
        g=construir_grafo(self.db)
        a="ev:"+new["digest"]
        nodes={n["id"]:n for n in g["nodos"]}
        self.assertFalse(nodes["ev:"+old["digest"]]["vigente"])
        self.assertTrue(nodes[a]["vigente"])
        self.assertIn({"origen":a,"destino":"ev:"+old["digest"],"relacion":"SUSTITUYE",
                       "calificacion":"HISTORIAL_AUDITADO"},g["aristas"])
        self.assertIn({"origen":a,"destino":"ev:"+self.events[1]["digest"],"relacion":"DEPENDE_DE",
                       "calificacion":"DECLARADA_NO_DEMOSTRADA"},g["aristas"])
        self.assertEqual(g["metricas"]["relaciones_declaradas"],1)
        self.assertEqual(g["metricas"]["dependencias_logicas_demostradas"],0)

    def test_exclusion(self):
        r=registros()[3]
        registrar(self.db,r["id"],"M02",r,{"reference":"other","sha256":None})
        g=construir_grafo(self.db)
        self.assertNotIn("CERTIFICADO_LEAN",g["metricas"]["por_tipo"])
        self.assertNotIn("OBJETIVO_FORMAL",g["metricas"]["por_tipo"])
        self.assertEqual(g["metricas"]["por_tipo"]["EVIDENCIA_VERSION"],5)

    def test_determinismo(self):
        before=self.db.read_bytes()
        g=construir_grafo(self.db)
        self.assertEqual(g,construir_grafo(self.db,expected_head=g["registry_head"]))
        self.assertEqual(before,self.db.read_bytes())
        h=g.pop("sha256_grafo")
        self.assertEqual(h,digest(g))
        with self.assertRaises(ValueError): construir_grafo(self.db,expected_head="0"*64)

    def test_html(self):
        g=construir_grafo(self.db)
        g["nodos"][0]["etiqueta"]="<script>test</script>"
        h=html_grafo(g)
        self.assertNotIn("<script>",h)
        self.assertIn("&lt;script&gt;",h)
        self.assertIn("Content-Security-Policy",h)
        self.assertIn("AUDITA_OBJETIVO",h)
        self.assertIn("href=\"index.html\"",h)

    def test_cli_integrado(self):
        dest=Path(self.tmp.name)/"panel"
        p=subprocess.run([sys.executable,"-m","herramientas.panel_osl_math",
            "--db",str(self.db),"--output",str(dest),"--grafo"],
            capture_output=True,text=True,encoding="utf-8",timeout=60)
        self.assertEqual(p.returncode,0,p.stderr)
        g=json.loads((dest/"grafo.json").read_text(encoding="utf-8"))
        panel=json.loads((dest/"panel.json").read_text(encoding="utf-8"))
        self.assertEqual(g["sha256_panel"],panel["sha256_panel"])
        self.assertEqual(g["registry_head"],panel["registry_head"])
        self.assertIn('href="grafo.html"',(dest/"index.html").read_text(encoding="utf-8"))
        self.assertIn("AUDITA_OBJETIVO",(dest/"grafo.html").read_text(encoding="utf-8"))


if __name__=="__main__": unittest.main()
