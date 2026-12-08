import unittest
from unittest.mock import patch
import numpy as np
from lab.orquestacion import PROFILE,ejecutar
from lab.orquestador_no_lineal import FAMILIAS,_pred_jac,predecir

CASES={"exponencial":{"A":8.,"k":.3},"exponencial_offset":{"A":8.,"k":.3,"C":2.},
"exponencial_racional":{"b1":.2,"b2":.05,"b3":.02},
"saturacion_exponencial":{"b1":20.,"b2":.3},"saturacion_racional":{"b1":20.,"b2":.3}}
def req(f="exponencial",budget=2):
    p=CASES[f];x=np.linspace(.5,6,30).tolist();y=predecir(f,x,p).tolist()
    return {"perfil":PROFILE,"operacion":"ajuste_no_lineal","entrada":{"familia":f,"x_calibracion":x,
        "observado_calibracion":y,"inicial":{k:v*1.2 for k,v in p.items()}},
        "presupuesto":{"max_ajustes":budget,"segundos":30}}

class TestNoLineal(unittest.TestCase):
    def test_jacobianos(self):
        x=np.linspace(.5,6,12)
        for f,p in CASES.items():
            q=np.log([p[k] for k in FAMILIAS[f]]);_,j=_pred_jac(f,x,np.exp(q))
            num=[]
            for i in range(len(q)):
                delta=np.zeros(len(q));delta[i]=1e-5
                num.append((_pred_jac(f,x,np.exp(q+delta))[0]-_pred_jac(f,x,np.exp(q-delta))[0])/2e-5)
            np.testing.assert_allclose(j,np.column_stack(num),rtol=1e-7,atol=1e-8)
    def test_cinco_familias(self):
        try:import scipy
        except ImportError:self.skipTest("optional SciPy")
        for f in CASES:
            with self.subTest(f=f):
                r=ejecutar(req(f));self.assertEqual(r["estado"],"VERIFICADO_NUMERICAMENTE",r)
                self.assertEqual(r["ajustes_ejecutados"],2)
                self.assertEqual(r["veredicto_cientifico"],"NO_EMITIDO")
                np.testing.assert_allclose(list(r["resultado"]["parametros"].values()),list(CASES[f].values()),rtol=1e-5)
    def test_un_ajuste(self):
        try:import scipy
        except ImportError:self.skipTest("optional SciPy")
        r=ejecutar(req(budget=1));self.assertEqual(r["estado"],"PENDIENTE_CONTRASTE");self.assertEqual(r["ajustes_ejecutados"],1)
    def test_reservado_rechazado(self):
        s=req();s["entrada"]["observado_reservado"]=[1]
        with self.assertRaises(ValueError):ejecutar(s)
    def test_familia_no_permitida(self):
        s=req();s["entrada"]["familia"]="arbitraria"
        with self.assertRaises(ValueError):ejecutar(s)
    def test_parametros_invalidos(self):
        s=req();s["entrada"]["inicial"]["k"]=0
        with self.assertRaises(ValueError):ejecutar(s)
    def test_dominio_negativo(self):
        s=req();s["entrada"]["x_calibracion"][0]=-1
        with self.assertRaises(ValueError):ejecutar(s)
    def test_datos_insuficientes(self):
        s=req();s["entrada"]["x_calibracion"]=[1,2];s["entrada"]["observado_calibracion"]=[3,4]
        with self.assertRaises(ValueError):ejecutar(s)
    def test_tiempo_cooperativo(self):
        try:import scipy
        except ImportError:self.skipTest("optional SciPy")
        with patch("lab.orquestador_no_lineal.time.monotonic",side_effect=[0,31]):
            r=ejecutar(req())
        self.assertEqual(r["estado"],"PRESUPUESTO_AGOTADO")
        self.assertEqual(r["ajustes_ejecutados"],0)
    def test_sin_scipy(self):
        with patch.dict("sys.modules",{"scipy":None}):
            r=ejecutar(req())
        self.assertEqual(r["estado"],"PENDIENTE_MOTOR")

class TestPuenteNoLineal(unittest.TestCase):
    def test_manifiesto(self):
        import tempfile,json,hashlib
        from pathlib import Path
        from lab.orquestador_manifiesto import preparar
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);csv=b"x,y\n1,3\n2,4\n3,5\n4,999\n"
            (root/"d.csv").write_bytes(csv)
            m={"datasets":[{"id":"d","ruta":"d.csv","sha256":hashlib.sha256(csv).hexdigest(),"filas":4,
                "variables":["x"],"observables":["y"],"unidades":{"x":"u","y":"v"},
                "calibracion":[0,1,2],"reservado":[3]}]}
            raw=json.dumps(m).encode();(root/"manifiesto.json").write_bytes(raw)
            spec={"familia":"no_lineal","modelo":"exponencial","variable":"x","observable":"y",
                "dominio":[0,5],"inicial":{"A":8.,"k":.3}}
            p=preparar(root,"d",hashlib.sha256(raw).hexdigest(),spec,{"max_ajustes":2,"segundos":30})
            self.assertEqual(p["solicitud"]["operacion"],"ajuste_no_lineal")
            self.assertEqual(p["solicitud"]["entrada"]["observado_calibracion"],[3,4,5])
            self.assertEqual(p["plan"]["terminos"],["A","k"])

if __name__=="__main__":unittest.main()
