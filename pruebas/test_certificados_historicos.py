import copy
import unittest
from lab.certificados_historicos import verificar_raiz


class TestCertificadosHistoricos(unittest.TestCase):
    def test_box_region_fija(self):
        # N=2, bit 0 uno, bit 1 cero. Fila 2: d=+1, RHS=-1.
        c={"level":38,"kind":"box","weights":[[2,1]],"margin":1}
        r=verificar_raiz(2,0,1,2,c)
        self.assertEqual(r["balanceadas"],1)
        self.assertEqual(r["estado"],"EXCLUSION_REGIONAL_VERIFICADA")
        self.assertEqual(r["optimalidad_global"],"NO_EVALUADA")

    def test_cardinalidad(self):
        # N=2, bit 0 fijo a uno; balance obliga bit 1 a cero.
        c={"level":38,"kind":"cardinality","weights":[[2,1]],"margin":1}
        self.assertEqual(verificar_raiz(2,0,1,0,c)["margen"],1)

    def test_nivel40(self):
        c={"level":40,"kind":"box","weights":[[2,2]],"margin":2}
        self.assertEqual(verificar_raiz(2,0,1,2,c)["margen"],2)

    def test_corrupcion(self):
        original={"level":38,"kind":"box","weights":[[2,1]],"margin":1}
        for field,value in [("margin",2),("margin",True),("weights",[]),
                            ("weights",[[2,-1]]),("weights",[[2,1],[2,1]]),
                            ("weights",[[999,1]]),("weights",[[2,True]]),
                            ("level",39),("kind","desconocido")]:
            c=copy.deepcopy(original);c[field]=value
            with self.subTest(field=field,value=value), self.assertRaises(ValueError):
                verificar_raiz(2,0,1,2,c)

    def test_umbral_factible(self):
        c={"level":38,"kind":"box","weights":[[2,1]],"margin":1}
        with self.assertRaises(ValueError):
            verificar_raiz(2,1,1,2,c)

    def test_region_invalida(self):
        c={"level":38,"kind":"box","weights":[[2,1]],"margin":1}
        for args in [(2,0,1,1),(2,0,4,0),(3,0,1,2),(2,0,3,0)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                verificar_raiz(*args,c)


if __name__=="__main__":
    unittest.main()
