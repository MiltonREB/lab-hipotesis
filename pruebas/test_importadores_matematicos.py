import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from math import comb
from lab.descubrimientos import correlaciones
from lab.importadores_matematicos import importar_f40, F40_SHA256, MAX_BYTES


def fixture():
    x = 388975876700544000
    return {"N68": {"mask": str(x), "ones": 34, "energy": 14,
                    "bits_LSB_first": format(x, "068b")[::-1],
                    "correlations": {str(k):v for k,v in correlaciones(68,x).items()},
                    "total_balanced": str(comb(68,34)),
                    "complement_reps": str(comb(68,34)//2)},
            "CD01": {"n":28, "mask":"155666684", "energy":7,
                     "neighbors":{"8":139,"9":57}},
            "CD05": {"n":30,"A":93190760,"B":1032127087,
                     "path":[93190760,92666474,92633710,84245103,218446447,
                             486873711,495258223,1032127087],
                     "energies":[7,8,8,8,8,8,8,6],
                     "geodesic_reachable_counts_cap8":[1,8,4,0,0,0,0]}}


class TestImportadores(unittest.TestCase):
    def run_bytes(self, raw, trust_fixture=False):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"evidencia.json"
            p.write_bytes(raw)
            if trust_fixture:
                with patch("lab.importadores_matematicos.F40_SHA256",
                           hashlib.sha256(raw).hexdigest()):
                    result=importar_f40(p)
            else:
                result=importar_f40(p)
            self.assertEqual(p.read_bytes(),raw)
            return result

    def run_fixture(self, obj):
        return self.run_bytes(json.dumps(obj).encode(),True)

    def test_importacion(self):
        r=self.run_fixture(fixture())
        self.assertEqual(r["motor"],"PRDU-D V2")
        self.assertEqual(len(r["registros"]),3)
        self.assertTrue(all(x["novedad"]=="NO_EVALUADA" for x in r["registros"]))
        self.assertEqual(r["registros"][0]["detalle"]["optimalidad_global"],"NO_EVALUADA")
        self.assertEqual(r["registros"][2]["detalle"]["distancia_restringida"],7)

    def test_hash_no_autorizado(self):
        with self.assertRaisesRegex(ValueError,"hash"):
            self.run_bytes(json.dumps(fixture()).encode())
        self.assertEqual(len(F40_SHA256),64)

    def test_manipulacion_semantica(self):
        for section,key,value in [("N68","energy",13),("N68","ones",33),
                                  ("N68","total_balanced","1"),
                                  ("N68","bits_LSB_first","0"*68),
                                  ("CD01","neighbors",{"8":196}),
                                  ("CD05","B",1),("CD05","energies",[7]*8),
                                  ("CD05","geodesic_reachable_counts_cap8",[1]*7)]:
            obj=fixture()
            obj[section][key]=value
            with self.subTest(section=section,key=key), self.assertRaises(ValueError):
                self.run_fixture(obj)

    def test_claves_duplicadas(self):
        with self.assertRaisesRegex(ValueError,"duplicada"):
            self.run_bytes(b'{"N68":{},"N68":{}}',True)

    def test_nan(self):
        with self.assertRaises(ValueError):
            self.run_bytes(b'{"N68":NaN}',True)

    def test_presupuesto(self):
        with self.assertRaisesRegex(ValueError,"grande"):
            self.run_bytes(b" "* (MAX_BYTES+1),True)

    def test_esquema(self):
        obj=fixture()
        obj["extra"]={}
        with self.assertRaises(ValueError):
            self.run_fixture(obj)


if __name__=="__main__":
    unittest.main()
