"""M07.1a: bounded, calibration-only linear least squares.

NumPy SVD generates a candidate; optional SciPy GELSY independently
recomputes the numerical solution. This is neither a scientific verdict
nor a formal proof. Time budgets are cooperative, not process deadlines.
"""
import math
import time
import numpy as np
from .orquestacion import respuesta

MAX_ROWS=20_000
MAX_COLS=64
MAX_CELLS=1_000_000
MAX_CONDITION=1e8
RTOL=1e-7
ATOL=1e-10

def _finite_number(v):
    return type(v) in (int,float) and math.isfinite(v)

def _inputs(v):
    if set(v)!={"matriz_calibracion","observado_calibracion"}:
        raise ValueError("only calibration matrix and response are accepted")
    x,y=v["matriz_calibracion"],v["observado_calibracion"]
    if type(x) is not list or type(y) is not list or not 2<=len(x)<=MAX_ROWS or len(y)!=len(x):
        raise ValueError("invalid row count")
    if type(x[0]) is not list or not 1<=len(x[0])<=MAX_COLS:
        raise ValueError("invalid column count")
    n,p=len(x),len(x[0])
    if n<=p or n*p>MAX_CELLS:
        raise ValueError("insufficient residual degrees of freedom or matrix too large")
    if any(type(row) is not list or len(row)!=p or not all(_finite_number(v) for v in row) for row in x) or not all(_finite_number(v) for v in y):
        raise ValueError("rectangular finite numeric calibration required")
    a,b=np.asarray(x,dtype=float),np.asarray(y,dtype=float)
    if np.max(np.abs(a))>1e100 or np.max(np.abs(b))>1e100:
        raise ValueError("rescale data before fitting")
    return a,b

def _contrast(a,y):
    from scipy import __version__
    from scipy.linalg import lstsq
    coef,_,rank,_=lstsq(a,y,lapack_driver="gelsy")
    return coef,int(rank),__version__

def ajustar_lineal(s,plan):
    a,y=_inputs(s["entrada"])
    started=time.monotonic()
    budget=s["presupuesto"]
    def expired():return time.monotonic()-started>budget["segundos"]
    used=0
    def finish(state,result=None,**extra):
        return respuesta(s,plan,state,result,ajustes_ejecutados=used,
            presupuesto_temporal="COOPERATIVO_NO_LIMITE_DURO",
            alcance="AJUSTE_CALIBRACION_NO_VALIDACION_CIENTIFICA",**extra)
    if expired():return finish("PRESUPUESTO_AGOTADO")
    coef,_,rank,singular=np.linalg.lstsq(a,y,rcond=None);used+=1
    if expired():return finish("PRESUPUESTO_AGOTADO")
    if int(rank)!=a.shape[1] or singular[-1]<=0:
        return finish("PENDIENTE_CONDICIONAMIENTO",motivo="rango insuficiente")
    cond=float(singular[0]/singular[-1])
    if not math.isfinite(cond) or cond>MAX_CONDITION or not np.all(np.isfinite(coef)):
        return finish("PENDIENTE_CONDICIONAMIENTO",motivo="condicion fuera del alcance")
    pred=a@coef
    if not np.all(np.isfinite(pred)):
        return finish("FAIL_NUMERICO")
    residual=pred-y
    # Scaled first-order residual: diagnostic, not a universal certificate.
    station=float(np.linalg.norm(a.T@residual)/(np.linalg.norm(a)*max(np.linalg.norm(y),np.linalg.norm(pred),1e-300)))
    if not math.isfinite(station) or station>RTOL:
        return finish("FAIL_NUMERICO",motivo="residuo de optimalidad excesivo")
    result={"coeficientes":coef.tolist(),"rmse_calibracion":float(np.sqrt(np.mean(residual**2))),
            "filas":int(a.shape[0]),"columnas":int(a.shape[1]),"rango":int(rank),"condicion":cond,
            "residuo_optimalidad_escalado":station,"motor":"numpy-svd","numpy_version":np.__version__}
    if budget["max_ajustes"]<2:
        return finish("PENDIENTE_CONTRASTE",result,motivo="presupuesto de un ajuste")
    if expired():return finish("PRESUPUESTO_AGOTADO")
    try:
        alt,rank2,version=_contrast(a,y);used+=1
    except ImportError:
        return finish("PENDIENTE_CONTRASTE",result,motivo="SciPy no instalado")
    except (ValueError,np.linalg.LinAlgError):
        return finish("FAIL_CONTRASTE",result,motivo="fallo del segundo ajuste")
    if expired():return finish("PRESUPUESTO_AGOTADO")
    ap=a@alt
    agrees=bool(rank2==rank and np.all(np.isfinite(alt)) and np.all(np.isfinite(ap)) and
                np.allclose(ap,pred,rtol=RTOL,atol=ATOL) and np.allclose(alt,coef,rtol=RTOL,atol=ATOL))
    result["contraste"]={"motor":"scipy-gelsy","version":version,"rango":rank2,
                         "coincide":agrees,"rtol":RTOL,"atol":ATOL}
    return finish("VERIFICADO_NUMERICAMENTE" if agrees else "FAIL_CONTRASTE",result)
