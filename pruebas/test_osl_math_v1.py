import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from herramientas.verificar_osl_math_v1 import verificar, ROOT, PATHS


class TestPerfilV1(unittest.TestCase):
    def test_manifest(self):
        r=verificar()
        self.assertEqual(r["status"],"PASS",r["mismatches"])
        self.assertEqual(r["files"],12)

    def test_mutacion(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in PATHS|{"docs/OSL_MATH_V1_MANIFEST.json"}:
                dest=root/name
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/name,dest)
            self.assertEqual(verificar(root)["status"],"PASS")
            p=root/"lab/adaptador_q.py"
            p.write_bytes(p.read_bytes()+b"\n# mutation\n")
            self.assertEqual(verificar(root)["mismatches"],["lab/adaptador_q.py"])

    def test_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/"math.sqlite"
            def run(*args,ok=True):
                p=subprocess.run([sys.executable,"-m","herramientas.registro_osl_math",
                                  "--db",str(db),*args],cwd=ROOT,capture_output=True,
                                 text=True,encoding="utf-8",timeout=60)
                if not ok:
                    self.assertNotEqual(p.returncode,0)
                    return
                self.assertEqual(p.returncode,0,p.stderr)
                return json.loads(p.stdout)
            a=run("iniciar")
            self.assertEqual(a["registros"],4)
            self.assertEqual(run("iniciar"),a)
            s=run("auditar","--head",a["head"])
            self.assertEqual(s["eventos"],4)
            req={"id":"CONTROL-CLI","kind":"NTT",
                 "evidence":{"input_hex":"0001","output_hex":"000000000000000001000000"},
                 "source":{"reference":"synthetic control","sha256":None},
                 "links":[{"relation":"RELACIONADO_CON","digest":
                           s["ultimas_versiones"]["F40-N68"]["digest"]}]}
            f=Path(d)/"request.json"
            f.write_text(json.dumps(req),encoding="utf-8")
            b=run("registrar",str(f))
            self.assertEqual(b["result"]["estado"],"PASS")
            self.assertEqual(run("registrar",str(f)),b)
            req["evidence"]["output_hex"]="000000000000000002000000"
            f.write_text(json.dumps(req),encoding="utf-8")
            c=run("registrar",str(f))
            self.assertEqual(c["version"],2)
            self.assertEqual(c["result"]["estado"],"FAIL")
            self.assertEqual(c["supersedes"],b["digest"])
            self.assertEqual(run("auditar","--head",c["digest"])["eventos"],6)
            run("auditar","--head",a["head"],ok=False)


if __name__=="__main__": unittest.main()
