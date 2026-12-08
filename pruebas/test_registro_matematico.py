import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from lab.registro_matematico import registrar,auditar,importar_m02,ZERO
from lab.adaptador_erdos import MODELO
from lab.certificados_discretos import generar_exclusion
from pruebas.test_adaptador_lean import fixture

SOURCE={"reference":"fixture","sha256":None}
I={"version":1,"domain":"packing","parameters":{"candidates":[{"id":"a","resources":["r1"]},{"id":"b","resources":["r2"]}]}}


class TestRegistro(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"registro.sqlite"

    def add(self,id="P1",w=None,links=None):
        w=["a"] if w is None else w
        return registrar(self.db,id,"PACKING",{"instance":I,"witness":w,
                         "objective":len(w),"cover":["r1","r2"]},SOURCE,links)

    def test_versiones(self):
        a=self.add()
        self.assertEqual(a,self.add())
        b=self.add(w=["a","b"])
        state=auditar(self.db,b["digest"])
        self.assertEqual(len(state["events"]),2)
        self.assertEqual(a["version"],1)
        self.assertEqual(a["previous"],ZERO)
        self.assertEqual(b["version"],2)
        self.assertEqual(b["supersedes"],a["digest"])
        self.assertEqual(b["previous"],a["digest"])
        self.assertEqual(a["result"]["estado"],"FACTIBLE_VERIFICADO")
        self.assertEqual(b["result"]["estado"],"OPTIMO_EXACTO")
        self.assertEqual(state["latest"]["P1"],b)

    def test_relaciones(self):
        a=self.add()
        b=self.add("P2",links=[{"relation":"CONTRASTA_CON","digest":a["digest"]}])
        self.assertEqual(auditar(self.db)["latest"]["P2"],b)
        with self.assertRaises(ValueError):
            self.add("P3",links=[{"relation":"DEPENDE_DE","digest":"f"*64}])
        self.assertEqual(len(auditar(self.db)["events"]),2)

    def test_m02(self):
        initial=importar_m02(self.db)
        self.assertEqual(len(initial),4)
        self.assertEqual(importar_m02(self.db),initial)
        state=auditar(self.db)
        self.assertEqual(len(state["events"]),4)
        self.assertEqual([x["result"]["validez"] for x in initial],
                         ["VERIFICADO_COMPUTACIONAL"]*3+["PENDIENTE_REVISION"])

    def test_adaptadores(self):
        cases=[
            ("E","ERDOS",{"modelo":MODELO,"N":4,"bits":"1100","E":2,
              "procedencia":{"motor":"fixture","referencia":"control","sha256":"0"*64}}),
            ("N","NTT",{"input_hex":"0001","output_hex":"000000000000000001000000"}),
            ("Q","Q",{"qubits":1,"gates":[],"amplitudes":[[1,0],[0,0]]}),
            ("L","LEAN",fixture()[0]),
            ("D","EXCLUSION",generar_exclusion(4,0)),
            ("O","OPTIMO_DISCRETO",{"cert":generar_exclusion(4,0),"mask":9}),
            ("R","EXCLUSION_REGIONAL",{"n":2,"h":0,"x":1,"z":2,
                 "cert":{"level":38,"kind":"box","weights":[[2,1]],"margin":1}})]
        for id,kind,e in cases:
            r=registrar(self.db,id,kind,e,SOURCE)
            self.assertEqual(r["novelty"],"NO_EVALUADA")
            self.assertEqual(r["source_authentication"],"NO_VERIFICADA")
        s=auditar(self.db)
        self.assertEqual(len(s["events"]),7)
        self.assertEqual(s["latest"]["N"]["result"]["estado"],"PASS")
        self.assertEqual(s["latest"]["Q"]["result"]["estado"],"PASS")
        self.assertEqual(s["latest"]["L"]["result"]["demostracion_formal"],"NO_VERIFICADA_POR_OSL")
        self.assertEqual(s["latest"]["O"]["result"]["estado"],"OPTIMO_EXACTO")
        self.assertEqual(s["latest"]["R"]["result"]["alcance"],"REGION")

    def test_fail_retained(self):
        r=registrar(self.db,"N","NTT",{"input_hex":"0001","output_hex":"000000000000000002000000"},SOURCE)
        self.assertEqual(r["result"]["estado"],"FAIL")
        self.assertEqual(auditar(self.db)["head"],r["digest"])

    def test_no_injected_verdict(self):
        self.add()
        with self.assertRaises(ValueError):
            registrar(self.db,"P2","PACKING",{"instance":I,"witness":["a"],"objective":1,"cover":None,"result":"PASS"},SOURCE)
        with self.assertRaises(ValueError):
            registrar(self.db,"P1","Q",{"qubits":1,"gates":[],"amplitudes":[[1,0],[0,0]]},SOURCE)
        self.assertEqual(len(auditar(self.db)["events"]),1)

    def test_mutated_result_even_rehashed(self):
        self.add()
        with sqlite3.connect(self.db) as c:
            raw=c.execute("SELECT body FROM events").fetchone()[0]
            b=json.loads(raw);b["result"]["estado"]="OPTIMO_EXACTO"
            raw=json.dumps(b,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)
            c.execute("UPDATE events SET body=?,digest=?",(raw,hashlib.sha256(raw.encode()).hexdigest()))
        with self.assertRaises(ValueError): auditar(self.db)
        with self.assertRaises(ValueError): self.add("P2")

    def test_external_anchor(self):
        a=self.add()
        b=self.add("P2")
        with sqlite3.connect(self.db) as c:
            c.execute("DELETE FROM events WHERE seq=2")
        self.assertEqual(auditar(self.db)["head"],a["digest"])
        with self.assertRaises(ValueError): auditar(self.db,b["digest"])

    def test_invalid_request(self):
        self.add()
        for id,kind in [("x / y","PACKING"),("P2","OTHER")]:
            with self.assertRaises(ValueError): registrar(self.db,id,kind,{},SOURCE)
        with self.assertRaises(ValueError):
            registrar(self.db,"P2","NTT",{"input_hex":"00 01","output_hex":""},SOURCE)
        self.assertEqual(len(auditar(self.db)["events"]),1)

    def test_no_creation_on_audit(self):
        with self.assertRaises(sqlite3.OperationalError): auditar(self.db)
        self.assertFalse(self.db.exists())


if __name__=="__main__": unittest.main()
