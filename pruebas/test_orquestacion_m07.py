import unittest
from unittest.mock import patch
import numpy as np
from lab.orquestacion import PROFILE,planificar,ejecutar,normalizar,ROUTES

def solicitud(op="ajuste_lineal",entrada=None,max_ajustes=2):
    return {"perfil":PROFILE,"operacion":op,
            "entrada":entrada if entrada is not None else {"matriz_calibracion":[[1,0],[1,1],[1,2],[1,3]],"observado_calibracion":[2,5,8,11]},
            "presupuesto":{"max_ajustes":max_ajustes,"segundos":30}}

class TestM070(unittest.TestCase):
    def test_rutas_separadas(self):
        for op,(route,engines,state) in ROUTES.items():
            p=planificar(solicitud(op,{}))
            self.assertEqual(p["orquestador"],route)
            self.assertEqual(p["estado"],state)
    def test_no_ejecuta_motores_pendientes(self):
        for op in ROUTES:
            if ROUTES[op][2]!="IMPLEMENTADO":
                r=ejecutar(solicitud(op,{}))
                self.assertEqual(r["estado"],"PENDIENTE_INTEGRACION")
                self.assertIsNone(r["resultado"])
                self.assertEqual(r["veredicto_cientifico"],"NO_EMITIDO")
    def test_hash_canonico_y_copia(self):
        s=solicitud();a,h=normalizar(s)
        self.assertEqual(h,normalizar(dict(reversed(list(s.items()))))[1])
        s["entrada"]["observado_calibracion"][0]=3
        self.assertNotEqual(h,normalizar(s)[1]);self.assertEqual(a["entrada"]["observado_calibracion"][0],2)
    def test_rechaza_operacion_arbitraria(self):
        with self.assertRaises(ValueError):planificar(solicitud("shell",{}))
    def test_rechaza_nan_y_bool_presupuesto(self):
        s=solicitud();s["entrada"]["observado_calibracion"][0]=float("nan")
        with self.assertRaises(ValueError):normalizar(s)
        with self.assertRaises(ValueError):normalizar(solicitud(max_ajustes=True))
    def test_no_acepta_datos_reservados(self):
        s=solicitud();s["entrada"]["observado_reservado"]=[1]
        with self.assertRaises(ValueError):ejecutar(s)
    def test_matriz_invalida(self):
        for x,y in [([[1],[1,2]],[1,2]),([[1,2],[2,3]],[1,2]),([[True],[2]],[1,2])]:
            with self.assertRaises(ValueError):ejecutar(solicitud(entrada={"matriz_calibracion":x,"observado_calibracion":y}))

class TestM071(unittest.TestCase):
    def test_ajuste_sin_contraste(self):
        r=ejecutar(solicitud(max_ajustes=1))
        self.assertEqual(r["estado"],"PENDIENTE_CONTRASTE")
        self.assertEqual(r["ajustes_ejecutados"],1)
        np.testing.assert_allclose(r["resultado"]["coeficientes"],[2,3])
        self.assertEqual(r["veredicto_cientifico"],"NO_EMITIDO")
    def test_contraste_real_si_scipy_disponible(self):
        try:import scipy
        except ImportError:self.skipTest("optional SciPy")
        r=ejecutar(solicitud())
        self.assertEqual(r["estado"],"VERIFICADO_NUMERICAMENTE")
        self.assertEqual(r["ajustes_ejecutados"],2)
        self.assertTrue(r["resultado"]["contraste"]["coincide"])
    def test_scipy_ausente(self):
        with patch("lab.orquestador_estadistico._contrast",side_effect=ImportError):
            r=ejecutar(solicitud())
        self.assertEqual(r["estado"],"PENDIENTE_CONTRASTE")
    def test_contraste_discrepante(self):
        with patch("lab.orquestador_estadistico._contrast",return_value=(np.array([2.,4.]),2,"test")):
            r=ejecutar(solicitud())
        self.assertEqual(r["estado"],"FAIL_CONTRASTE")
    def test_rango_insuficiente(self):
        r=ejecutar(solicitud(entrada={"matriz_calibracion":[[1,1],[1,1],[1,1]],"observado_calibracion":[2,3,4]}))
        self.assertEqual(r["estado"],"PENDIENTE_CONDICIONAMIENTO")
    def test_presupuesto_temporal(self):
        with patch("lab.orquestador_estadistico.time.monotonic",side_effect=[0,31]):
            r=ejecutar(solicitud())
        self.assertEqual(r["estado"],"PRESUPUESTO_AGOTADO")
        self.assertEqual(r["ajustes_ejecutados"],0)

if __name__=="__main__":unittest.main()
