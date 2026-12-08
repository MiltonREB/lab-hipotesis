import hashlib
import itertools
import random
import struct
import tempfile
import unittest
from pathlib import Path
from lab.adaptador_ntt import referencia, verificar, verificar_archivos, comparar_par, MAX_LENGTH


def directo(bits):
    n=len(bits)
    c=[0]*(2*n-1)
    for i,x in enumerate(bits):
        for j,y in enumerate(bits):
            if x==1 and y==0:
                c[n-1+i-j]+=1
    return c


def empaquetar(values):
    return struct.pack("<"+"I"*len(values),*values)


class TestNTT(unittest.TestCase):
    def test_exhaustivo(self):
        casos=0;coeficientes=0
        for n in range(2,17,2):
            for ones in itertools.combinations(range(n),n//2):
                a=set(ones)
                bits=bytes(int(i in a) for i in range(n))
                exact=directo(bits)
                r=verificar(bits,empaquetar(exact))
                self.assertEqual(r["estado"],"PASS")
                casos+=1;coeficientes+=len(exact)
        self.assertEqual(casos,17576)
        self.assertEqual(coeficientes,524056)

    def test_convencion(self):
        self.assertEqual(referencia(bytes([0,1])),[0,0,1])
        self.assertEqual(referencia(bytes([1,0])),[1,0,0])

    def test_aleatorio(self):
        rng=random.Random(606010)
        for n in [64,126,128,510,512]:
            b=[0]*(n//2)+[1]*(n//2);rng.shuffle(b)
            b=bytes(b)
            self.assertEqual(referencia(b),directo(b))

    def test_limites(self):
        b=bytes([0,1])*(MAX_LENGTH//2)
        c=referencia(b)
        self.assertEqual(len(c),2*MAX_LENGTH-1)
        self.assertEqual(sum(c),(MAX_LENGTH//2)**2)
        self.assertEqual(max(c),MAX_LENGTH//2)
        for bad in (b"",b"\x00",b"\x00\x02",b"\x00\x00",b+[1] if False else b+b"\x00\x01",bytearray([0,1])):
            with self.subTest(n=len(bad)),self.assertRaises(ValueError):
                referencia(bad)

    def test_discrepancias(self):
        b=bytes([0,1])
        for values in ([1,0,0],[0,1,1],[0,0,2]):
            r=verificar(b,empaquetar(values))
            self.assertEqual(r["estado"],"FAIL")
            self.assertGreater(r["discrepancias"],0)
        with self.assertRaises(ValueError):
            verificar(b,b"\0"*11)
        self.assertEqual(verificar(b,struct.pack(">III",0,0,1))["estado"],"FAIL")

    def test_archivos(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/"in.bin";b=Path(d)/"out.bin"
            a.write_bytes(bytes([0,1]));b.write_bytes(empaquetar([0,0,1]))
            r=verificar_archivos(a,b)
            self.assertEqual(r["estado"],"PASS")
            self.assertEqual(r["sha256_salida"],hashlib.sha256(b.read_bytes()).hexdigest())
            self.assertEqual(r["procedencia"],"NO_AUTENTICADA")
            a.write_bytes(bytes(MAX_LENGTH+1))
            with self.assertRaises(ValueError): verificar_archivos(a,b)

    def test_rendimiento(self):
        b=bytes([0,1]);out=empaquetar([0,0,1]);bad=empaquetar([1,0,0])
        r=comparar_par(b,out,out,25,100,misma_configuracion=True)
        self.assertEqual(r["razon_aceleracion"],4)
        self.assertEqual(r["reduccion_tiempo_pct"],75)
        r=comparar_par(b,bad,out,25,100,misma_configuracion=True)
        self.assertEqual(r["estado"],"FAIL_EXACTITUD")
        self.assertIsNone(r["razon_aceleracion"])
        for a,c,same in ((0,1,True),(1,True,True),(1,1,False)):
            with self.assertRaises(ValueError):
                comparar_par(b,out,out,a,c,misma_configuracion=same)


if __name__=="__main__": unittest.main()
