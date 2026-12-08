"""M07.0: versioned request envelope and capability-driven routing.

No dynamic imports, shell commands, private engines or arbitrary callbacks.
A routing decision is not evidence that a planned backend is executable.
"""
import hashlib
import json
import math

PROFILE = "osl-engine-request-v1"
MAX_JSON = 4_000_000
ROUTES = {
    "ajuste_lineal": ("OSL-STAT", ("numpy-svd", "scipy-gelsy"), "IMPLEMENTADO"),
    "diagnostico_lineal": ("OSL-STAT", ("statsmodels-ols-qr",), "IMPLEMENTADO"),
    "ajuste_no_lineal": ("OSL-STAT", ("scipy-trf", "scipy-dogbox"), "IMPLEMENTADO"),
    "optimizacion_combinatoria": ("OSL-OPT", ("prdu-d-v2", "highs", "cp-sat"), "PENDIENTE"),
    "correlacion_binaria_exacta": ("OSL-NTT", ("prdu-ntt",), "PENDIENTE"),
    "calculo_simbolico": ("OSL-SYM", ("sympy", "mathematica"), "PENDIENTE"),
    "demostracion_formal": ("OSL-FORMAL", ("lean4",), "PENDIENTE"),
    "busqueda_modelos": ("OSL-DISCOVERY", ("prdu-d-v2",), "PENDIENTE"),
    "simulacion_cuantica": ("OSL-QUANTUM", ("prdu-q", "prdu-cubit"), "PENDIENTE"),
    "investigacion_hibrida": ("OSL-HYBRID", (), "PENDIENTE"),
}

def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")

def _json_value(v, depth=0):
    if depth > 12:
        raise ValueError("payload depth exceeded")
    if v is None or type(v) in (bool, str):
        return
    if type(v) is int:
        if abs(v) > 2**63-1:
            raise ValueError("integer outside profile")
        return
    if type(v) is float:
        if not math.isfinite(v):
            raise ValueError("nonfinite value")
        return
    if type(v) is list:
        for x in v: _json_value(x, depth+1)
        return
    if type(v) is dict and all(type(k) is str for k in v):
        for x in v.values(): _json_value(x, depth+1)
        return
    raise ValueError("strict JSON values required")

def normalizar(solicitud):
    if type(solicitud) is not dict or set(solicitud) != {"perfil","operacion","entrada","presupuesto"}:
        raise ValueError("invalid request fields")
    _json_value(solicitud)
    if solicitud["perfil"] != PROFILE or type(solicitud["operacion"]) is not str or solicitud["operacion"] not in ROUTES:
        raise ValueError("unsupported profile or operation")
    if type(solicitud["entrada"]) is not dict:
        raise ValueError("input object required")
    b=solicitud["presupuesto"]
    if type(b) is not dict or set(b)!={"max_ajustes","segundos"}:
        raise ValueError("invalid budget")
    if type(b["max_ajustes"]) is not int or not 1<=b["max_ajustes"]<=100:
        raise ValueError("invalid fit budget")
    if type(b["segundos"]) not in (int,float) or not 0<b["segundos"]<=300:
        raise ValueError("invalid time budget")
    raw=_canonical(solicitud)
    if len(raw)>MAX_JSON:
        raise ValueError("request too large")
    return json.loads(raw),hashlib.sha256(raw).hexdigest()

def planificar(solicitud):
    s,digest=normalizar(solicitud)
    route,engines,state=ROUTES[s["operacion"]]
    return {"perfil":"osl-engine-plan-v1","sha256_solicitud":digest,
            "operacion":s["operacion"],"orquestador":route,
            "motores_candidatos":list(engines),"estado":state,
            "presupuesto":s["presupuesto"],"veredicto_cientifico":"NO_EMITIDO"}

def respuesta(s,plan,estado,resultado=None,**extra):
    return {"perfil":"osl-engine-response-v1","sha256_solicitud":plan["sha256_solicitud"],
            "operacion":s["operacion"],"orquestador":plan["orquestador"],
            "estado":estado,"resultado":resultado,"veredicto_cientifico":"NO_EMITIDO",
            **extra}

def ejecutar(solicitud):
    s,_=normalizar(solicitud)
    plan=planificar(s)
    if plan["estado"]!="IMPLEMENTADO":
        return respuesta(s,plan,"PENDIENTE_INTEGRACION",motivo="No se ejecuta un motor no integrado.")
    if s["operacion"]=="diagnostico_lineal":
        from .orquestador_diagnostico import diagnosticar
        return diagnosticar(s,plan)
    if s["operacion"]=="ajuste_no_lineal":
        from .orquestador_no_lineal import ajustar_no_lineal
        return ajustar_no_lineal(s,plan)
    from .orquestador_estadistico import ajustar_lineal
    return ajustar_lineal(s,plan)
