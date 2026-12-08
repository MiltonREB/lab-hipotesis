import unittest
from herramientas.auditar_osl_math_rc1 import verificar_arbol,reproducir,FILES,QUERIES


class TestRC1(unittest.TestCase):
    def test_inventario(self):
        r=verificar_arbol(check_tracked=False)
        self.assertEqual(r["archivos_base"],153)
        self.assertEqual(r["perfil_v1"]["files"],12)
        self.assertEqual(r["perfil_v1"]["status"],"PASS")
        self.assertEqual(len(r["sha256"]),158)

    def test_reproduccion(self):
        r=reproducir()
        self.assertEqual(r["estado"],"PASS")
        self.assertEqual(r["comparaciones"],len(FILES)+len(QUERIES))
        self.assertEqual(r["paquete"],"NO_SUMINISTRADO")
        self.assertEqual(r["replay_nuevo"],"NO_EJECUTADO")


if __name__=="__main__": unittest.main()
