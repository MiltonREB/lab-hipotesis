import copy
import hashlib
import tempfile
import unittest
from pathlib import Path
from lab.biblioteca_matematica import registros, evaluar, catalogo, digest, verificar_fuente


class TestBibliotecaMatematica(unittest.TestCase):
    def test_catalogo(self):
        items = catalogo()["registros"]
        self.assertEqual(len(items), 4)
        self.assertEqual(len({r["id"] for r in items}), 4)
        self.assertEqual([r["validez"] for r in items],
                         ["VERIFICADO_COMPUTACIONAL"] * 3 + ["PENDIENTE_REVISION"])
        self.assertTrue(all(r["novedad"] == "NO_EVALUADA" for r in items))

    def test_alcance(self):
        items = catalogo()["registros"]
        self.assertEqual([r["alcance"] for r in items],
                         ["INSTANCIA"] * 3 + ["GENERAL_CONDICIONAL"])
        self.assertEqual(items[0]["detalle_verificacion"]["optimalidad"], "NO_EVALUADA")

    def test_hash_determinista(self):
        for r in registros():
            self.assertEqual(digest(r), digest(dict(reversed(list(r.items())))))
            self.assertEqual(evaluar(r)["sha256_registro"], digest(r))

    def test_manipulacion(self):
        for original in registros():
            for campo, valor in [("novedad", "CONFIRMADA"), ("enunciado", "otro"),
                                 ("sha256_fuente", "0" * 64), ("alcance", "UNIVERSAL")]:
                r = copy.deepcopy(original)
                r[campo] = valor
                with self.subTest(id=r["id"], campo=campo):
                    with self.assertRaises(ValueError):
                        evaluar(r)

    def test_evidencia_manipulada(self):
        r = registros()[0]
        r["evidencia"]["h"] = 13
        with self.assertRaises(ValueError):
            evaluar(r)

    def test_fuente_incorrecta(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "fuente.json"
            p.write_bytes(b"{}")
            self.assertFalse(verificar_fuente(registros()[0], p))

    def test_id_desconocido(self):
        with self.assertRaises(ValueError):
            evaluar({"id": "NO_EXISTE"})


if __name__ == "__main__":
    unittest.main()
