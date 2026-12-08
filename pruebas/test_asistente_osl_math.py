import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from lab.asistente_osl_math import consultar,digest
from lab.registro_matematico import importar_m02,registrar
from lab.biblioteca_matematica import registros


class TestAsistenteOSL(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"math.sqlite"
        importar_m02(self.db)

    def test_resumen(self):
        r=consultar(self.db,"resumen")["resultado"]
        self.assertEqual(r["biblioteca"]["proposiciones"],5)
        self.assertEqual(r["biblioteca"]["originalidad_confirmada"],0)
        self.assertEqual(r["certificados"]["teoremas_en_certificados"],19)

    def test_proposiciones(self):
        p=consultar(self.db,"proposicion","P04")["resultado"]
        self.assertEqual(p["id"],"F05-EQUIVALENCIA")
        self.assertEqual(p["validez"],"PENDIENTE_REVISION")
        self.assertEqual(p["certificado"]["estado_formal"],"LEAN_CI_PASS_ALCANCE_DECLARADO")
        p=consultar(self.db,"proposicion","P05")["resultado"]
        self.assertEqual(p["evidencia_derivada"]["atribucion_alternativa"],"EXTERNA")

    def test_busqueda(self):
        a=consultar(self.db,"buscar","mínimo local",1)
        b=consultar(self.db,"buscar","minimo local",1)
        self.assertEqual(a["resultado"],b["resultado"])
        self.assertEqual(len(a["resultado"]),1)
        self.assertGreater(a["coincidencias_totales"],1)
        self.assertEqual(a["resultado"][0]["puntuacion"],2)

    def test_abstencion(self):
        for mode in ("buscar","proposicion","relaciones"):
            r=consultar(self.db,mode,"zzzzunknown000")
            self.assertEqual(r["estado"],"SIN_COINCIDENCIA")
            self.assertFalse(r["resultado"])
        for mode,q,limit in (("invalid","",10),("buscar","",10),
                             ("resumen","no",10),("buscar","x",51)):
            with self.assertRaises(ValueError): consultar(self.db,mode,q,limit)

    def test_relaciones(self):
        r=consultar(self.db,"relaciones","P04")["resultado"]
        self.assertTrue(any(a["relacion"]=="CERTIFICADO_VINCULADO" for a in r["aristas"]))
        self.assertTrue(any(a["calificacion"]=="REVISION_SEMANTICA_DOCUMENTADA" for a in r["aristas"]))
        self.assertTrue(any(n["tipo"]=="CERTIFICADO_LEAN" for n in r["nodos"]))

    def test_exclusion(self):
        p=registros()[3]
        registrar(self.db,p["id"],"M02",p,{"reference":"other","sha256":None})
        self.assertEqual(consultar(self.db,"proposicion","P04")["estado"],"SIN_COINCIDENCIA")
        self.assertEqual(consultar(self.db,"certificados")["resultado"]["certificados"],[])

    def test_determinismo(self):
        before=self.db.read_bytes()
        r=consultar(self.db,"pendientes")
        self.assertEqual(r,consultar(self.db,"pendientes",expected_head=r["registry_head"]))
        self.assertEqual(before,self.db.read_bytes())
        h=r.pop("sha256_respuesta")
        self.assertEqual(h,digest(r))
        with self.assertRaises(ValueError): consultar(self.db,"resumen",expected_head="0"*64)

    def test_cli(self):
        r=subprocess.run([sys.executable,"-m","herramientas.asistente_osl_math",
           "--db",str(self.db),"proposicion","P04"],capture_output=True,text=True,
           encoding="utf-8",timeout=90)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout),consultar(self.db,"proposicion","P04"))


if __name__=="__main__": unittest.main()
