import hashlib
import itertools
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from lab.adaptador_erdos import MODELO, verificar_testigo, verificar_archivo_origen, importar


def record(bits, e, sha='0'*64):
    return {'modelo':MODELO,'N':len(bits),'bits':bits,'E':e,
            'procedencia':{'motor':'fixture','referencia':'control','sha256':sha}}


class TestErdos(unittest.TestCase):
    def test_oraculo(self):
        count=0
        for n in range(2,13,2):
            for ones in itertools.combinations(range(n),n//2):
                zeros=set(range(n))-set(ones)
                c=Counter(i-j for i in ones for j in zeros)
                bits=''.join('1' if i in ones else '0' for i in range(n))
                r=verificar_testigo(record(bits,max(c.values())))
                self.assertEqual(r['correlaciones'],{d:c[d] for d in range(1-n,n) if d})
                count+=1
        self.assertEqual(count,1274)

    def test_simetria(self):
        bits='11010010'
        a=verificar_testigo(record(bits,3))
        for b in (bits[::-1],bits.translate(str.maketrans('01','10'))):
            self.assertEqual(verificar_testigo(record(b,3))['correlaciones'],
                             {-d:v for d,v in a['correlaciones'].items()})

    def test_limites(self):
        for k,v in [('N',True),('N',7),('N',4098),('bits','1110'),('E',True),('E',1),('modelo','circular')]:
            r=record('1100',2);r[k]=v
            with self.subTest(k=k,v=v),self.assertRaises(ValueError):
                verificar_testigo(r)

    def test_procedencia(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'original';p.write_bytes(b'original')
            r=record('1100',2,hashlib.sha256(b'original').hexdigest())
            self.assertTrue(verificar_archivo_origen(r,p))
            p.write_bytes(b'alterado')
            self.assertFalse(verificar_archivo_origen(r,p))
            result=verificar_testigo(r)
            for k in ('optimalidad','novedad'):
                self.assertEqual(result[k],'NO_EVALUADA')
            self.assertEqual(result['origen'],'DECLARADO_NO_AUTENTICADO')

    def test_importar(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'r.json';p.write_text(json.dumps(record('1100',2)),encoding='utf-8')
            self.assertEqual(importar(p)['energia'],2)
            p.write_text('{"N":4,"N":6}',encoding='utf-8')
            with self.assertRaises(ValueError): importar(p)
            p.write_bytes(b' '*65537)
            with self.assertRaises(ValueError): importar(p)


if __name__=='__main__': unittest.main()
