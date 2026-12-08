"""External user pilot: NIST Chwirut1; RC1 evaluator unchanged."""
import numpy as np
from scipy.optimize import least_squares
from lab.contrato import Modelo,Hipotesis,Dominio,Parametro

def fit(model,variables,observado,parametros,names):
    x0=[parametros[k] for k in names]
    def residual(v):
        return model.predecir(variables,dict(zip(names,v)))["respuesta"]-observado
    opt=least_squares(residual,x0,bounds=(1e-9,np.inf),ftol=1e-11,xtol=1e-11,
                      gtol=1e-11,max_nfev=2000,x_scale="jac")
    if not opt.success or not np.all(np.isfinite(opt.x)):
        raise ValueError("nonlinear fit did not converge")
    return dict(zip(names,map(float,opt.x)))

class Exponencial(Modelo):
    id="nist_exp_baseline"
    nombre="Exponencial simple"
    version="1.0.0"
    observables=("respuesta",)
    requiere=("distancia",)
    supuestos="Respuesta positiva y decaimiento exponencial."
    PARAMETROS=(Parametro("A",100.0,"unidad_tabla_y",False),
                Parametro("k",0.5,"1/unidad_tabla_x",False))
    def predecir(self,v,p):
        return {"respuesta":p["A"]*np.exp(-p["k"]*v["distancia"])}
    def ajustar(self,v,y,p):
        return fit(self,v,y,p,("A","k"))

class ExponencialOffset(Exponencial):
    id="nist_exp_offset"
    nombre="Exponencial con offset positivo"
    PARAMETROS=Exponencial.PARAMETROS+(Parametro("C",1.0,"unidad_tabla_y",False),)
    def predecir(self,v,p):
        return {"respuesta":p["C"]+p["A"]*np.exp(-p["k"]*v["distancia"])}
    def ajustar(self,v,y,p):
        return fit(self,v,y,p,("A","k","C"))

class Chwirut(Hipotesis):
    id="nist_chwirut1"
    nombre="Contraste retrospectivo del modelo Chwirut1"
    version="1.0.0"
    observables=("respuesta",)
    requiere=("distancia",)
    enunciado="El modelo exponencial racional publicado por NIST reduce el RMSE reservado al menos 10% frente a una exponencial simple."
    prediccion_diferenciadora="La respuesta disminuye con una forma distinta de la exponencial simple; se exige separacion resoluble segun T03."
    dominio=Dominio("Distancias tabuladas de Chwirut1; unidades fisicas no explicitadas en el archivo",
                    {"distancia":(0.5,6.0)},("No se extrapola.","Mediciones repetidas; particion por filas, no por bloques independientes.","No se conoce incertidumbre instrumental por fila."))
    observable_objetivo="respuesta"
    unidad_observable="unidad_tabla_y"
    dataset_id="nist_chwirut1"
    baseline=Exponencial()
    baselines_alternativos=(ExponencialOffset(),)
    metrica="rmse"
    umbral_mejora=0.10
    factor_diferenciacion=1.0
    incertidumbre_declarada=float("nan")
    semilla=2026
    PARAMETROS=(Parametro("b1",0.1,"1/unidad_tabla_x",False),
                Parametro("b2",0.01,"1/unidad_tabla_y",False),
                Parametro("b3",0.02,"1/(unidad_tabla_x*unidad_tabla_y)",False))
    def predecir(self,v,p):
        x=v["distancia"]
        return {"respuesta":np.exp(-p["b1"]*x)/(p["b2"]+p["b3"]*x)}
    def ajustar(self,v,y,p):
        return fit(self,v,y,p,("b1","b2","b3"))

def registrar():
    return [Exponencial(),ExponencialOffset(),Chwirut()]
