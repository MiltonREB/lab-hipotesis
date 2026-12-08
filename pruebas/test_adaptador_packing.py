import copy
import itertools
import json
import random
import tempfile
import unittest
from pathlib import Path
from lab.adaptador_packing import verificar, leer_instancia


def instance(rows):
    return {"version":1,"domain":"packing","parameters":{"candidates":[
        {"id":i,"resources":list(s)} for i,s in enumerate(rows)]}}


def oracle(rows):
    valid=[]
    for bits in itertools.product((0,1),repeat=len(rows)):
        selected=[i for i,b in enumerate(bits) if b]
        if all(not(set(rows[i]) & set(rows[j])) for i,j in itertools.combinations(selected,2)):
            valid.append(selected)
    return valid


class TestPacking(unittest.TestCase):
    def test_optimos_referencia(self):
        for rows in ([["a","b"],["a"],["b"],["c"],["c","d"]],
                     [["a","b"],["a"],["b"],["c"]]):
            r=verificar(instance(rows),[1,2,3],3,["a","b","c"])
            self.assertEqual(r["estado"],"OPTIMO_EXACTO")
            self.assertEqual(max(map(len,oracle(rows))),3)
            self.assertEqual(r["brecha_absoluta"],0)

    def test_oraculo_aleatorio(self):
        rng=random.Random(20261208)
        total=0
        for _ in range(32):
            rows=[rng.sample(range(5),rng.randint(1,3)) for _ in range(6)]
            valid=oracle(rows); opt=max(map(len,valid))
            for w in valid:
                r=verificar(instance(rows),w,len(w),list(sorted(set().union(*map(set,rows)))))
                self.assertLessEqual(r["cota_inferior"],opt)
                self.assertGreaterEqual(r["cota_superior"],opt)
                if r["estado"]=="OPTIMO_EXACTO":
                    self.assertEqual(len(w),opt)
            total+=64
        self.assertEqual(total,2048)

    def test_cota_no_optima(self):
        r=verificar(instance([[1],[1,2],[2]]),[1],1,[1,2])
        self.assertEqual(r["estado"],"FACTIBLE_VERIFICADO")
        self.assertEqual(r["brecha_absoluta"],1)
        self.assertEqual(r["novedad"],"NO_EVALUADA")

    def test_testigos_invalidos(self):
        i=instance([[1],[1,2],[2]])
        for w,v in [([0,1],2),([0,0],2),([3],1),([True],1),([0],2),([0],True)]:
            with self.subTest(w=w,v=v),self.assertRaises(ValueError):
                verificar(i,w,v)

    def test_cobertura_invalida(self):
        i=instance([[1],[2]])
        for c in ([1],[1,1,2],[1,2,3],[],[True,2]):
            with self.subTest(c=c),self.assertRaises(ValueError):
                verificar(i,[0],1,c)

    def test_instancias_invalidas(self):
        for rows in ([[]],[[1,1]],[[True]],[]):
            with self.subTest(rows=rows),self.assertRaises(ValueError):
                verificar(instance(rows),[],0)
        i=instance([[1],[2]])
        i["parameters"]["candidates"][1]["id"]=0
        with self.assertRaises(ValueError): verificar(i,[],0)

    def test_lectura(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"i.json"
            i=instance([[1],[2]])
            raw=json.dumps(i).encode();p.write_bytes(raw)
            obj,sha=leer_instancia(p)
            self.assertEqual(obj,i)
            import hashlib
            self.assertEqual(sha,hashlib.sha256(raw).hexdigest())
            p.write_text('{"version":1,"version":2}')
            with self.assertRaises(ValueError): leer_instancia(p)

    def test_hash_modelo(self):
        i=instance([[1],[2]])
        a=verificar(i,[0],1)
        i["seed"]=123
        self.assertEqual(a["sha256_modelo"],verificar(i,[0],1)["sha256_modelo"])
        i["parameters"]["candidates"][1]["resources"]=[3]
        self.assertNotEqual(a["sha256_modelo"],verificar(i,[0],1)["sha256_modelo"])


if __name__=="__main__": unittest.main()
