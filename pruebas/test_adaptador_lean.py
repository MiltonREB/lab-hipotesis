import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from lab.adaptador_lean import verificar, leer_manifest, MODEL, ROLES


def fixture():
    data={r:("synthetic-"+r).encode() for r in ROLES}
    manifest={"modelo":MODEL,
              "source":{"repository":"fixture/repo","commit":"a"*40,"lean_version":"4.34.1"},
              "checker":{"name":"Nanoda","version":"0.4.32","commit":"b"*40},
              "targets":3,"declarations":12,"exit_code":0,
              "axioms":["propext","Quot.sound","Classical.choice"],"hard_error":True,
              "artifacts":{r:{"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b)}
                           for r,b in data.items()}}
    return manifest,data


class TestLean(unittest.TestCase):
    def test_complete_integrity_not_proof(self):
        m,data=fixture()
        with tempfile.TemporaryDirectory() as d:
            paths={}
            for r,b in data.items():
                paths[r]=Path(d)/r
                paths[r].write_bytes(b)
            v=verificar(m,paths)
            self.assertEqual(v["integridad_artefactos"],"PASS")
            self.assertEqual(v["politica_declarada"],"COMPATIBLE")
            self.assertEqual(v["demostracion_formal"],"NO_VERIFICADA_POR_OSL")
            self.assertEqual(v["replay_independiente"],"NO_EJECUTADO")
            self.assertEqual(v["vinculo_enunciados"],"NO_VERIFICADO")
            self.assertEqual(v["autenticidad_productor"],"NO_VERIFICADA")

    def test_missing(self):
        m,_=fixture()
        v=verificar(m)
        self.assertEqual(v["integridad_artefactos"],"PARCIAL")
        self.assertTrue(all(x=="PENDIENTE" for x in v["artefactos"].values()))
        self.assertEqual(v["demostracion_formal"],"NO_VERIFICADA_POR_OSL")

    def test_mutation(self):
        m,data=fixture()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"log"
            p.write_bytes(data["log"]+b"!")
            self.assertEqual(verificar(m,{"log":p})["integridad_artefactos"],"FAIL")
            p.write_bytes(data["log"])
            self.assertEqual(verificar(m,{"log":p})["artefactos"]["log"],"COINCIDE")
            m["artifacts"]["log"]["bytes"]+=1
            self.assertEqual(verificar(m,{"log":p})["integridad_artefactos"],"FAIL")

    def test_axioms(self):
        for bad in ("sorryAx","custom_axiom","Lean.ofReduceBool"):
            m,_=fixture()
            m["axioms"].append(bad)
            v=verificar(m)
            self.assertEqual(v["politica_declarada"],"NO_COMPATIBLE")
            self.assertIn(bad,v["axiomas_no_permitidos"])

    def test_policy(self):
        for k,bad in (("hard_error",False),("exit_code",1)):
            m,_=fixture();m[k]=bad
            self.assertEqual(verificar(m)["politica_declarada"],"NO_COMPATIBLE")

    def test_schema(self):
        for k,bad in (("targets",True),("targets",0),("declarations",2),
                      ("exit_code",-1),("hard_error",1),("axioms",["propext","propext"]),
                      ("modelo","other"),("artifacts",{})):
            m,_=fixture();m[k]=bad
            with self.subTest(k=k,bad=bad),self.assertRaises(ValueError):
                verificar(m)
        m,_=fixture()
        with self.assertRaises(ValueError): verificar(m,{"other":"path"})
        m["artifacts"]["log"]["sha256"]="invalid"
        with self.assertRaises(ValueError): verificar(m)

    def test_file(self):
        m,_=fixture()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"manifest.json"
            p.write_text(json.dumps(m),encoding="utf-8")
            self.assertEqual(verificar(leer_manifest(p)),verificar(m))
            p.write_text('{"targets":3,"targets":9}',encoding="utf-8")
            with self.assertRaises(ValueError): leer_manifest(p)
            p.write_text('{"targets":NaN}',encoding="utf-8")
            with self.assertRaises(ValueError): leer_manifest(p)


if __name__=="__main__": unittest.main()
