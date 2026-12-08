"""M07.1d: descriptive OLS diagnostics on calibration rows only.

Statsmodels is optional. Tests are exploratory, not gates of the scientific
protocol. A declared order is not independently authenticated chronology.
"""
import math,time
import numpy as np
from .orquestacion import respuesta
from .orquestador_estadistico import _inputs,MAX_CONDITION

def _number(v):
    v=float(v)
    return v if math.isfinite(v) else None

def _test(stat,p,**extra):
    stat,p=_number(stat),_number(p)
    if stat is None or p is None or not 0<=p<=1:
        return {"estado":"PENDIENTE_NUMERICO"}
    return {"estado":"EJECUTADO","estadistico":stat,"p":p,
            "senal_exploratoria":p<.05,**extra}

def diagnosticar(s,plan):
    e=s["entrada"]
    if set(e)!={"matriz_calibracion","observado_calibracion","orden_secuencial_declarado"} or type(e["orden_secuencial_declarado"]) is not bool:
        raise ValueError("invalid OLS diagnostic fields")
    a,y=_inputs({k:e[k] for k in ("matriz_calibracion","observado_calibracion")})
    n,p=a.shape
    if n-p<5 or np.max(np.abs(a))>1e12 or np.max(np.abs(y))>1e12:
        raise ValueError("rescale or supply at least five residual degrees of freedom")
    started=time.monotonic();used=0;budget=s["presupuesto"]
    def expired():return time.monotonic()-started>budget["segundos"]
    def finish(state,result=None,**extra):
        return respuesta(s,plan,state,result,ajustes_ejecutados=used,
            presupuesto_temporal="COOPERATIVO_NO_LIMITE_DURO",
            alcance="DIAGNOSTICO_OLS_CALIBRACION_EXPLORATORIO",**extra)
    try:
        import statsmodels.api as sm
        import statsmodels
        from statsmodels.stats.diagnostic import het_breuschpagan
        from statsmodels.stats.stattools import jarque_bera,durbin_watson
    except ImportError:return finish("PENDIENTE_MOTOR",motivo="Statsmodels no instalado")
    if expired():return finish("PRESUPUESTO_AGOTADO")
    try:
        sv=np.linalg.svd(a,compute_uv=False)
        cond=sv[0]/sv[-1] if sv[-1]>0 else math.inf
        if not math.isfinite(cond) or cond>MAX_CONDITION:
            return finish("PENDIENTE_CONDICIONAMIENTO")
        fit=sm.OLS(y,a,missing="raise").fit(method="qr");used+=1
        if expired():return finish("PRESUPUESTO_AGOTADO")
        residual=np.asarray(fit.resid);rmse=float(np.sqrt(np.mean(residual**2)))
        if not np.all(np.isfinite(fit.params)) or not math.isfinite(rmse):
            return finish("FAIL_NUMERICO")
        result={"motor":"statsmodels-ols-qr","version":statsmodels.__version__,
            "filas":n,"columnas":p,"coeficientes":fit.params.tolist(),
            "rmse_calibracion":rmse,"condicion_diseno":float(cond),
            "grados_libertad_residual":int(fit.df_resid),
            "p_valores":"EXPLORATORIOS_SIN_CORRECCION_MULTIPLE",
            "orden":"DECLARADO_NO_AUTENTICADO" if e["orden_secuencial_declarado"] else "NO_DECLARADO"}
        # Require an explicit nonzero constant column for the BP model and VIF.
        const=np.flatnonzero(np.ptp(a,axis=0)==0)
        has_const=len(const)==1 and a[0,const[0]]!=0
        result["intercepto_explicito"]=bool(has_const)
        varying=[i for i in range(p) if i not in const]
        if has_const and varying:
            centered=a[:,varying]-np.mean(a[:,varying],axis=0)
            norms=np.linalg.norm(centered,axis=0)
            standardized=centered/norms
            gram=standardized.T@standardized
            gcond=float(np.linalg.cond(gram))
            if math.isfinite(gcond) and gcond<=1e12:
                vif=np.diag(np.linalg.inv(gram))
                result["colinealidad"]={"estado":"EJECUTADO","vif":[{"columna":i,"valor":float(v)} for i,v in zip(varying,vif)]}
            else:result["colinealidad"]={"estado":"PENDIENTE_CONDICIONAMIENTO"}
        else:result["colinealidad"]={"estado":"NO_APLICABLE_SIN_INTERCEPTO_O_PREDICTORES"}
        if rmse<=1e-12*max(float(np.max(np.abs(y))),1e-300):
            for k in ("heterocedasticidad","normalidad","autocorrelacion","influencia","errores_estandar_hc3"):
                result[k]={"estado":"NO_EVALUABLE_RESIDUO_DEGENERADO"}
            return finish("DIAGNOSTICO_EMITIDO",result)
        if expired():return finish("PRESUPUESTO_AGOTADO")
        if has_const and p>=2 and n>=max(20,2*p+5):
            if budget["max_ajustes"]>=2:
                used+=1
                lm,pval,_,_=het_breuschpagan(residual,a,robust=True)
                result["heterocedasticidad"]=_test(lm,pval,metodo="Koenker-Breusch-Pagan")
            else:result["heterocedasticidad"]={"estado":"PENDIENTE_PRESUPUESTO"}
        else:result["heterocedasticidad"]={"estado":"NO_EVALUABLE_DISENO_O_MUESTRA"}
        if n>=20:
            jb,pval,skew,kurt=jarque_bera(residual)
            result["normalidad"]=_test(jb,pval,metodo="Jarque-Bera",asimetria=_number(skew),curtosis=_number(kurt))
        else:result["normalidad"]={"estado":"NO_EVALUABLE_MUESTRA"}
        if e["orden_secuencial_declarado"]:
            dw=_number(durbin_watson(residual))
            result["autocorrelacion"]={"estado":"DESCRIPTIVO","durbin_watson":dw,
                "advertencia":"Orden declarado; no prueba formal ni inferencia causal."}
        else:result["autocorrelacion"]={"estado":"NO_EVALUABLE_ORDEN_NO_DECLARADO"}
        if expired():return finish("PRESUPUESTO_AGOTADO")
        # QR leverage; avoids n-by-n hat matrix or leave-one-out refits.
        q,_=np.linalg.qr(a,mode="reduced");h=np.sum(q*q,axis=1)
        if np.any(h>=1-1e-10):
            result["influencia"]={"estado":"PENDIENTE_LEVERAGE_UNITARIO"}
            result["errores_estandar_hc3"]={"estado":"PENDIENTE_LEVERAGE_UNITARIO"}
        else:
            mse=float(np.sum(residual**2)/(n-p))
            cooks=(residual**2/(p*mse))*h/(1-h)**2
            idx=np.argsort(-cooks,kind="stable")[:min(5,n)]
            result["influencia"]={"estado":"DESCRIPTIVO","umbral_heuristico":4/n,
                "filas_sobre_umbral":int(np.count_nonzero(cooks>4/n)),
                "max_leverage":float(np.max(h)),
                "mayores":[{"indice_calibracion":int(i),"cook":float(cooks[i]),"leverage":float(h[i])} for i in idx]}
            robust=fit.get_robustcov_results(cov_type="HC3").bse
            result["errores_estandar_hc3"]={"estado":"DESCRIPTIVO","valores":[_number(v) for v in robust]}
        if expired():return finish("PRESUPUESTO_AGOTADO")
        return finish("DIAGNOSTICO_EMITIDO",result)
    except (ValueError,np.linalg.LinAlgError,FloatingPointError,OverflowError):
        return finish("FAIL_NUMERICO",motivo="diagnostico fuera del alcance numerico")
