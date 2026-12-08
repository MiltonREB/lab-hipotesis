import copy
import unittest
from itertools import combinations
from collections import Counter
from math import comb
from lab.certificados_discretos import generar_exclusion, verificar_exclusion, verificar_optimo

REFERENCIAS = [(2,1,1),(4,1,9),(6,2,11),(8,2,139),(10,3,79),
               (12,3,2199),(14,3,14375),(16,4,49711)]


def oraculo(n):
    """Enumeracion directa sin llamar al generador o verificador."""
    best=n
    for ones in combinations(range(n),n//2):
        zeros=set(range(n))-set(ones)
        best=min(best,max(Counter(i-j for i in ones for j in zeros).values()))
    return best


class TestCertificados(unittest.TestCase):
    def test_ocho_optimos(self):
        for n,e,mask in REFERENCIAS:
            with self.subTest(n=n):
                self.assertEqual(oraculo(n),e)
                cert=generar_exclusion(n,e-1)
                proof=verificar_optimo(cert,mask)
                self.assertEqual(proof["estado"],"OPTIMO_EXACTO")
                self.assertEqual(proof["energia"],e)
                self.assertEqual(proof["balanceadas"],comb(n,n//2))
                self.assertEqual(proof["novedad"],"NO_EVALUADA")

    def test_orden_no_importa(self):
        c=generar_exclusion(8,1)
        expected=verificar_exclusion(c)
        c["hojas"].reverse()
        self.assertEqual(verificar_exclusion(c),expected)

    def test_cobertura_corrupta(self):
        c=generar_exclusion(8,1)
        for mode in ("ausente","duplicada"):
            b=copy.deepcopy(c)
            if mode=="ausente":
                b["hojas"].pop()
            else:
                b["hojas"].append(b["hojas"][0])
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                verificar_exclusion(b)

    def test_poda_corrupta(self):
        c=generar_exclusion(8,1)
        for rule in ("BALANCE","CORRELACION"):
            b=copy.deepcopy(c)
            leaf=next(x for x in b["hojas"] if x["regla"]==rule)
            if rule=="BALANCE":
                leaf.update(p="")
            else:
                leaf.update(d=0)
            with self.subTest(rule=rule), self.assertRaises(ValueError):
                verificar_exclusion(b)

    def test_umbral_factible(self):
        with self.assertRaises(ValueError):
            generar_exclusion(8,2)
        c=generar_exclusion(8,1)
        c["h"]=2
        with self.assertRaises(ValueError):
            verificar_exclusion(c)

    def test_testigo_incorrecto(self):
        c=generar_exclusion(8,1)
        for mask in (0,15):
            with self.subTest(mask=mask), self.assertRaises(ValueError):
                verificar_optimo(c,mask)

    def test_dominio(self):
        for n,h in [(0,0),(3,1),(22,1),(8,-1),(8,5),(True,0),(8,True)]:
            with self.subTest(n=n,h=h), self.assertRaises(ValueError):
                generar_exclusion(n,h)

    def test_esquema(self):
        for c in ({}, {"version":True,"n":4,"h":0,"hojas":[]},
                  {"version":1,"n":4,"h":0,"hojas":[]}):
            with self.subTest(c=c), self.assertRaises(ValueError):
                verificar_exclusion(c)


if __name__=="__main__":
    unittest.main()
