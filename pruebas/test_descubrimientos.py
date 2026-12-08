"""Regresiones procedentes de REVALIDACION_TESTIGOS.json, respaldo F40."""
import unittest
from lab.descubrimientos import (energia, verificar_cota, perfil_local,
                                  verificar_camino, capas_geodesicas, correlaciones)


class TestDescubrimientos(unittest.TestCase):
    def test_n68(self):
        x = 388975876700544000
        self.assertEqual(x.bit_count(), 34)
        self.assertEqual(energia(68, x), 14)
        self.assertTrue(verificar_cota(68, x, 14)["verificado"])
        self.assertFalse(verificar_cota(68, x, 13)["verificado"])
        self.assertEqual(verificar_cota(68, x, 14)["optimalidad"], "NO_EVALUADA")
        self.assertEqual(correlaciones(68, x)[-29], 14)

    def test_cd01(self):
        p = perfil_local(28, 155666684)
        self.assertEqual(p["energia"], 7)
        self.assertEqual(p["vecinos"], 196)
        self.assertEqual(p["histograma"], {8: 139, 9: 57})
        self.assertTrue(p["minimo_local_estricto"])

    def test_cd05(self):
        camino = [93190760, 92666474, 92633710, 84245103, 218446447,
                  486873711, 495258223, 1032127087]
        p = verificar_camino(30, camino, 8)
        self.assertTrue(p["verificado"])
        self.assertEqual(p["pasos"], 7)
        self.assertEqual(p["energias"], [7, 8, 8, 8, 8, 8, 8, 6])
        g = capas_geodesicas(30, camino[0], camino[-1], 8)
        self.assertEqual(g["distancia_libre"], 6)
        self.assertEqual(g["capas"], [1, 8, 4, 0, 0, 0, 0])
        self.assertFalse(g["geodesica_factible"])
        self.assertFalse(verificar_camino(30, camino, 7)["verificado"])
        self.assertFalse(verificar_camino(30, [camino[0], camino[-1]], 8)["verificado"])

    def test_rechazar_fuera_dominio(self):
        for n, x in [(0, 0), (3, 1), (4, -1), (4, 17), (4, 1), (4, True)]:
            with self.subTest(n=n, x=x):
                with self.assertRaises(ValueError):
                    energia(n, x)


if __name__ == "__main__":
    unittest.main()
