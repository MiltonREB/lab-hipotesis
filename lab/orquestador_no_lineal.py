"""M07.1c: bounded positive-parameter nonlinear least squares.
Two SciPy algorithms, analytic log-parameter Jacobian, local agreement only.
"""
import math,time
import numpy as np
from .orquestacion import respuesta

FAMILIAS={"exponencial":("A","k"),"exponencial_offset":("A","k","C"),
          "exponencial_racional":("b1","b2","b3"),
          "saturacion_exponencial":("b1","b2"),"saturacion_racional":("b1","b2")}
LOW=1e-12
HIGH=1e12
MAX_N=20000
MAX_NFEV=2000
RTOL=1e-5
ATOL=1e-8

def validar_modelo(familia,inicial):
    if type(familia) is not str or familia not in FAMILIAS:
        raise ValueError("unsupported nonlinear family")
    keys=FAMILIAS[familia]
    if type(inicial) is not dict or set(inicial)!=set(keys):
        raise ValueError("initial parameter keys mismatch")
    if any(type(v) not in (int,float) or not math.isfinite(v) or not LOW<v<HIGH for v in inicial.values()):
        raise ValueError("initial parameters must be positive and inside bounds")
    return keys

def _vector(v,lo,hi):
    if type(v) is not list or not 1<=len(v)<=MAX_N or any(type(x) not in (int,float) or not math.isfinite(x) or not lo<=x<=hi for x in v):
        raise ValueError("invalid nonlinear calibration vector")
    return np.asarray(v,dtype=float)

def _pred_jac(f,x,p):
    a,b=p[:2]
    if f in ("exponencial","exponencial_offset"):
        base=a*np.exp(-b*x); pred=base
        columns=[base,-b*x*base]
        if f=="exponencial_offset":
            pred=base+p[2];columns.append(np.full_like(x,p[2]))
    elif f=="exponencial_racional":
        den=b+p[2]*x
        pred=np.exp(-a*x)/den
        columns=[-a*x*pred,-pred*b/den,-pred*p[2]*x/den]
    elif f=="saturacion_exponencial":
        t=b*x;pred=-a*np.expm1(-t)
        columns=[pred,a*t*np.exp(-t)]
    elif f=="saturacion_racional":
        t=b*x;pred=a*t/(1+t)
        columns=[pred,a*t/(1+t)**2]
    else:raise ValueError("unsupported family")
    return pred,np.column_stack(columns)

def predecir(familia,x,parametros):
    keys=validar_modelo(familia,parametros)
    return _pred_jac(familia,_vector(x,0.,1e6),np.array([parametros[k] for k in keys]))[0]

class _Deadline(Exception):pass

def ajustar_no_lineal(s,plan):
    e=s["entrada"]
    if set(e)!={"familia","x_calibracion","observado_calibracion","inicial"}:
        raise ValueError("only declared nonlinear calibration fields accepted")
    f=e["familia"];keys=validar_modelo(f,e["inicial"])
    x=_vector(e["x_calibracion"],0.,1e6);y=_vector(e["observado_calibracion"],-1e12,1e12)
    if len(x)!=len(y) or len(x)<=len(keys):raise ValueError("insufficient calibration")
    started=time.monotonic();budget=s["presupuesto"];used=0;calls=0
    scale=max(float(np.max(np.abs(y))),1e-12)
    def check():
        if time.monotonic()-started>budget["segundos"]:raise _Deadline()
    def finish(state,result=None,**extra):
        return respuesta(s,plan,state,result,ajustes_ejecutados=used,evaluaciones_residuo=calls,
            presupuesto_temporal="COOPERATIVO_NO_LIMITE_DURO",
            alcance="AJUSTE_LOCAL_CALIBRACION_NO_PRUEBA_GLOBAL",**extra)
    try:
        from scipy.optimize import least_squares
        from scipy import __version__ as version
    except ImportError:return finish("PENDIENTE_MOTOR",motivo="SciPy no instalado")
    q0=np.log([e["inicial"][k] for k in keys])
    lower,upper=math.log(LOW),math.log(HIGH)
    def fun(q):
        nonlocal calls
        check();calls+=1
        return (_pred_jac(f,x,np.exp(q))[0]-y)/scale
    def jac(q):
        check();return _pred_jac(f,x,np.exp(q))[1]/scale
    def run(method):
        nonlocal used
        check();used+=1
        opt=least_squares(fun,q0.copy(),jac=jac,bounds=(lower,upper),
            method=method,x_scale="jac",ftol=1e-12,xtol=1e-12,gtol=1e-12,max_nfev=MAX_NFEV)
        check()
        p=np.exp(opt.x);pred,j=_pred_jac(f,x,p)
        sv=np.linalg.svd(j/scale,compute_uv=False)
        cond=float(sv[0]/sv[-1]) if sv[-1]>0 else math.inf
        # Numerical identifiability and stationarity, not global certification.
        ok=bool(opt.success and np.all(np.isfinite(pred)) and np.all(np.isfinite(p))
            and math.isfinite(cond) and cond<=1e8 and np.all(opt.active_mask==0)
            and float(opt.optimality)<=1e-6 and np.all(p>LOW) and np.all(p<HIGH))
        result={"motor":"scipy-"+method,"scipy_version":version,
            "parametros":dict(zip(keys,map(float,p))),"rmse_calibracion":float(np.sqrt(np.mean((pred-y)**2))),
            "condicion_jacobiano_log":cond if math.isfinite(cond) else None,
            "optimalidad":float(opt.optimality),"nfev":int(opt.nfev),"convergencia":bool(opt.success),
            "rango_admisible":ok}
        return ok,result,p,pred
    try:
        ok,a,pa,ya=run("trf")
        if not ok:return finish("PENDIENTE_CONVERGENCIA",a)
        if budget["max_ajustes"]<2:return finish("PENDIENTE_CONTRASTE",a)
        ok2,b,pb,yb=run("dogbox")
        agrees=bool(ok2 and np.allclose(pa,pb,rtol=RTOL,atol=ATOL)
            and np.allclose(ya,yb,rtol=RTOL,atol=ATOL))
        a["contraste"]={**b,"coincide":agrees,"rtol":RTOL,"atol":ATOL}
        return finish("VERIFICADO_NUMERICAMENTE" if agrees else "FAIL_CONTRASTE",a)
    except _Deadline:return finish("PRESUPUESTO_AGOTADO")
    except (ValueError,FloatingPointError,np.linalg.LinAlgError,OverflowError):
        return finish("FAIL_NUMERICO",motivo="ajuste no ejecutable dentro del perfil")
