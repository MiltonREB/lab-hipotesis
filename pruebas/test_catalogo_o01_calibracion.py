import unittest
import numpy as np
from lab import catalogo
from lab.contrato import Parametro
from pruebas.ayudas import contexto,hipotesis_con,ModeloConstante


class Ajustable(ModeloConstante):
    id="ajustable"
    PARAMETROS=(Parametro("c",0.0,"u",congelado=False),)
    def ajustar(self,variables,observado,parametros):
        self.y_seen=observado.copy()
        self.x_seen=variables["x"].copy()
        return {"c":float(np.mean(observado))}


class Invalido(Ajustable):
    id="invalido"
    def predecir(self,variables,parametros):
        return {"y":np.array([float("nan")])}


class Alterado(ModeloConstante):
    id="alterado"
    def ajustar(self,variables,observado,parametros):
        return {"c":99.0}


class TestO01Calibracion(unittest.TestCase):
    def ctx(self,*models,metrica="rmse"):
        return contexto(hipotesis=hipotesis_con(baselines_alternativos=models,metrica=metrica),
            observado=np.array([9.0,11.0,9.0,11.0]),
            observado_calibracion=np.array([10.0,10.0,10.0,10.0]),
            variables_calibracion={"x":np.array([100.,101.,102.,103.])},
            errores_reservado={"hipotesis":2.0,"baseline":4.0})

    def test_ajuste_solo_calibracion(self):
        m=Ajustable()
        c=self.ctx(m)
        o=catalogo._o01_baseline_alternativo(c)
        r=o.evidencia["resultados"][0]
        np.testing.assert_array_equal(m.y_seen,c.observado_calibracion)
        np.testing.assert_array_equal(m.x_seen,c.variables_calibracion["x"])
        self.assertEqual(r["parametros_calibrados"],{"c":10.0})
        self.assertEqual(r["error"],1.0)
        self.assertEqual(r["mejora"],-1.0)
        self.assertFalse(o.evidencia["gana_a_todos"])

    def test_un_invalido_impide_victoria(self):
        m=ModeloConstante()
        o=catalogo._o01_baseline_alternativo(self.ctx(m,Invalido()))
        a,b=o.evidencia["resultados"]
        self.assertTrue(a["superado"])
        self.assertFalse(b["superado"])
        self.assertFalse(o.evidencia["gana_a_todos"])

    def test_congelado_alterado(self):
        o=catalogo._o01_baseline_alternativo(self.ctx(Alterado()))
        self.assertIn("congelado",o.evidencia["resultados"][0]["error"])
        self.assertFalse(o.evidencia["gana_a_todos"])

    def test_error_cero_no_es_victoria(self):
        c=self.ctx(Ajustable())
        c.observado_reservado=np.full(4,10.0)
        o=catalogo._o01_baseline_alternativo(c)
        r=o.evidencia["resultados"][0]
        self.assertEqual(r["error"],0.0)
        self.assertIsNone(r["mejora"])
        self.assertFalse(o.evidencia["gana_a_todos"])

    def test_chi2_misma_escala(self):
        from lab import metricas
        c=self.ctx(Ajustable(),metrica="chi2_reducido")
        o=catalogo._o01_baseline_alternativo(c)
        expected=metricas.aplicar("chi2_reducido",np.full(4,10.0),
                                  c.observado_reservado,c.dataset.sigma("y"))
        self.assertEqual(o.evidencia["resultados"][0]["error"],expected)


if __name__=="__main__": unittest.main()
