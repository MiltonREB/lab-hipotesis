import unittest
from dataclasses import replace
from types import SimpleNamespace
import numpy as np
from lab import catalogo, metricas
from lab.contrato import Parametro
from pruebas.ayudas import contexto, hipotesis_con, ModeloConstante, conjunto_de_prueba


class BaselineAjustado(ModeloConstante):
    PARAMETROS=(Parametro("c",0.0,"u",congelado=False),)
    def ajustar(self,*args):
        raise AssertionError("O04 must not refit on external data")


class TestO04Holdout(unittest.TestCase):
    def ctx(self):
        h=hipotesis_con(dataset_validacion="externo",baseline=BaselineAjustado())
        return contexto(hipotesis=h,parametros_baseline={"c":10.0})

    def externo(self):
        return replace(conjunto_de_prueba(4),id="externo",uso="validacion_externa",
            calibracion=(),reservado=(),sha256_actual="1"*64,sha256_declarado="1"*64,
            columnas={"x":np.arange(4,dtype=float),"y":np.array([9.,11.,9.,11.])})

    def ejecutar(self,ctx=None,ds=None):
        c=ctx if ctx is not None else self.ctx()
        d=ds if ds is not None else self.externo()
        m=SimpleNamespace(ids=("externo",),cargar=lambda _:d)
        return catalogo._o04_holdout(c,catalogo.OpcionesVerificacion(manifiesto=m))

    def test_baseline_calibrado_sin_reajuste(self):
        r=self.ejecutar()
        self.assertEqual(r.estado,"EJECUTADA")
        self.assertEqual(r.evidencia["error_baseline"],1.0)
        self.assertEqual(r.evidencia["parametros_baseline_calibrados"],{"c":10.0})
        self.assertFalse(r.evidencia["supera_baseline"])
        self.assertEqual(r.evidencia["independencia"],"DECLARADA_NO_CERTIFICADA")

    def test_exige_uso_externo(self):
        r=self.ejecutar(ds=replace(self.externo(),uso="ajuste"))
        self.assertEqual(r.estado,"PENDIENTE")

    def test_hash_duplicado(self):
        r=self.ejecutar(ds=replace(self.externo(),sha256_actual="0"*64,sha256_declarado="0"*64))
        self.assertEqual(r.estado,"PENDIENTE")

    def test_unidades(self):
        self.assertEqual(self.ejecutar(ds=replace(self.externo(),unidades={"x":"otro","y":"u"})).estado,"PENDIENTE")

    def test_dominio(self):
        d=replace(self.externo(),columnas={"x":np.array([1.,2.,3.,101.]),"y":np.ones(4)})
        self.assertEqual(self.ejecutar(ds=d).estado,"PENDIENTE")

    def test_parametros_ausentes(self):
        c=self.ctx();c.parametros_baseline=None
        self.assertEqual(self.ejecutar(ctx=c).estado,"PENDIENTE")

    def test_no_finito(self):
        d=replace(self.externo(),columnas={"x":np.arange(4.),"y":np.array([1.,2.,3.,np.nan])})
        self.assertEqual(self.ejecutar(ds=d).estado,"PENDIENTE")

    def test_baseline_exacto(self):
        d=replace(self.externo(),columnas={"x":np.arange(4.),"y":np.full(4,10.)})
        r=self.ejecutar(ds=d)
        self.assertEqual(r.estado,"EJECUTADA")
        self.assertIsNone(r.evidencia["mejora"])
        self.assertFalse(r.evidencia["supera_baseline"])

    def test_chi2_escala_externa(self):
        c=self.ctx();c.hipotesis.metrica="chi2_reducido"
        d=replace(self.externo(),ruido={"y":0.5})
        r=self.ejecutar(ctx=c,ds=d)
        self.assertEqual(r.evidencia["error_baseline"],metricas.aplicar("chi2_reducido",np.full(4,10.),d.observado("y"),.5))


if __name__=="__main__": unittest.main()
