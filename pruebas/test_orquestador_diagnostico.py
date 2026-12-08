import unittest
from unittest.mock import patch
import numpy as np
from lab.orquestacion import PROFILE,ejecutar

def req(n=60,p=2,order=False,budget=2,exact=False):
    rng=np.random.default_rng(2026);x=np.linspace(-1,1,n)
    a=np.column_stack([np.ones(n),x]) if p==2 else np.column_stack([x])
    y=2*x+(1 if p==2 else 0)
    if not exact:y=y+rng.normal(0,.2,n)
    return {"perfil":PROFILE,"operacion":"diagnostico_lineal","entrada":{
        "matriz_calibracion":a.tolist(),"observado_calibracion":y.tolist(),"orden_secuencial_declarado":order},
        "presupuesto":{"max_ajustes":budget,"segundos":30}}
class TestDiagnostico(unittest.TestCase):
    def setUp(self):
        try:import statsmodels
        except ImportError:self.skipTest("optional Statsmodels")
    def test_ols(self):
        r=ejecutar(req());self.assertEqual(r["estado"],"DIAGNOSTICO_EMITIDO",r)
        self.assertEqual(r["ajustes_ejecutados"],2)
        self.assertEqual(r["veredicto_cientifico"],"NO_EMITIDO")
        d=r["resultado"];self.assertEqual(d["heterocedasticidad"]["estado"],"EJECUTADO")
        self.assertEqual(d["normalidad"]["estado"],"EJECUTADO")
        self.assertAlmostEqual(d["colinealidad"]["vif"][0]["valor"],1.)
        self.assertEqual(len(d["errores_estandar_hc3"]["valores"]),2)
    def test_orden(self):
        self.assertEqual(ejecutar(req())["resultado"]["autocorrelacion"]["estado"],"NO_EVALUABLE_ORDEN_NO_DECLARADO")
        d=ejecutar(req(order=True))["resultado"]
        self.assertTrue(0<=d["autocorrelacion"]["durbin_watson"]<=4)
        self.assertEqual(d["orden"],"DECLARADO_NO_AUTENTICADO")
    def test_influencia(self):
        s=req();s["entrada"]["observado_calibracion"][0]+=10
        d=ejecutar(s)["resultado"]["influencia"]
        self.assertEqual(d["mayores"][0]["indice_calibracion"],0)
        self.assertGreater(d["filas_sobre_umbral"],0)
    def test_budget(self):
        r=ejecutar(req(budget=1));self.assertEqual(r["ajustes_ejecutados"],1)
        self.assertEqual(r["resultado"]["heterocedasticidad"]["estado"],"PENDIENTE_PRESUPUESTO")
    def test_sin_intercepto(self):
        d=ejecutar(req(p=1))["resultado"]
        self.assertEqual(d["heterocedasticidad"]["estado"],"NO_EVALUABLE_DISENO_O_MUESTRA")
    def test_degenerado(self):
        d=ejecutar(req(exact=True))["resultado"]
        self.assertEqual(d["normalidad"]["estado"],"NO_EVALUABLE_RESIDUO_DEGENERADO")
    def test_rango_deficiente(self):
        s=req();s["entrada"]["matriz_calibracion"]=[[1,1]]*60
        self.assertEqual(ejecutar(s)["estado"],"PENDIENTE_CONDICIONAMIENTO")
    def test_muestra_pequena(self):
        d=ejecutar(req(n=10))["resultado"]
        self.assertEqual(d["normalidad"]["estado"],"NO_EVALUABLE_MUESTRA")
    def test_plazo(self):
        with patch("lab.orquestador_diagnostico.time.monotonic",side_effect=[0,31]):
            r=ejecutar(req())
        self.assertEqual(r["estado"],"PRESUPUESTO_AGOTADO")
        self.assertEqual(r["ajustes_ejecutados"],0)

class TestContratoDiagnostico(unittest.TestCase):
    def test_no_reservado(self):
        s=req();s["entrada"]["observado_reservado"]=[1]
        with self.assertRaises(ValueError):ejecutar(s)
    def test_orden_booleano(self):
        s=req();s["entrada"]["orden_secuencial_declarado"]=1
        with self.assertRaises(ValueError):ejecutar(s)
    def test_falta_motor(self):
        with patch.dict("sys.modules",{"statsmodels":None,"statsmodels.api":None}):
            self.assertEqual(ejecutar(req())["estado"],"PENDIENTE_MOTOR")
    def test_puente_anclado(self):
        import hashlib,json,tempfile
        from pathlib import Path
        from lab.orquestador_manifiesto import preparar_diagnostico,diagnosticar_desde_manifiesto
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);raw=b"x,y\n0,1\n1,2\n2,3\n3,4\n4,5\n5,6\n6,7\n7,8\n8,999\n"
            (root/"d.csv").write_bytes(raw)
            m={"datasets":[{"id":"d","ruta":"d.csv","sha256":hashlib.sha256(raw).hexdigest(),"filas":9,
               "variables":["x"],"observables":["y"],"unidades":{"x":"u","y":"v"},
               "calibracion":list(range(8)),"reservado":[8]}]}
            mr=json.dumps(m).encode();(root/"manifiesto.json").write_bytes(mr)
            model={"familia":"lineal","variables":["x"],"observable":"y","intercepto":True}
            args=(root,"d",hashlib.sha256(mr).hexdigest(),model,{"max_ajustes":2,"segundos":30})
            p=preparar_diagnostico(*args)
            self.assertEqual(p["solicitud"]["entrada"]["observado_calibracion"],list(range(1,9)))
            self.assertEqual(p["solicitud"]["operacion"],"diagnostico_lineal")
            with patch("lab.orquestador_manifiesto.ejecutar") as motor:
                with self.assertRaisesRegex(ValueError,"plan hash"):
                    diagnosticar_desde_manifiesto(*args,p["sha256_plan"],orden_secuencial_declarado=True)
                motor.assert_not_called()
if __name__=="__main__":unittest.main()
