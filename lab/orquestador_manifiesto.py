"""M07.1b: bind an allowlisted design to a pinned dataset snapshot.

Trusted local caller supplies the root and external manifest/plan anchors.
No arbitrary paths from an engine request; no reserved observations are
included in the engine envelope. Integrity is not proof of blindness.
"""
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path
import numpy as np
from .orquestacion import PROFILE, normalizar, ejecutar
from .datos import ErrorDeDatos

MAX_MANIFEST=1_000_000
MAX_CSV=16_000_000
MAX_ROWS=50_000
ID=re.compile(r"[A-Za-z0-9_-]{1,128}\Z")
HEX=re.compile(r"[0-9a-f]{64}\Z")

def _sha(raw): return hashlib.sha256(raw).hexdigest()
def _digest(v):
    return _sha(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8"))
def _anchor(v):
    if type(v) is not str or not HEX.fullmatch(v):
        raise ValueError("SHA256 anchor required")
    return v
def _read(path,limit):
    with path.open("rb") as f: raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError("file budget exceeded")
    return raw
def _pairs(pairs):
    r={}
    for k,v in pairs:
        if k in r:raise ValueError("duplicate JSON key")
        r[k]=v
    return r
def _reject(v):raise ValueError("nonfinite JSON constant")

def preparar(raiz,dataset_id,sha256_manifiesto,modelo,presupuesto):
    """Build a plan and calibration-only request from exact bytes.
    No writes, no arbitrary transforms and no inference of units or splits.
    """
    if type(dataset_id) is not str or not ID.fullmatch(dataset_id):raise ValueError("invalid dataset id")
    root=Path(raiz).resolve(strict=True)
    mpath=(root/"manifiesto.json").resolve(strict=True)
    if mpath.parent!=root:raise ValueError("manifest outside root")
    raw=_read(mpath,MAX_MANIFEST)
    if _sha(raw)!=_anchor(sha256_manifiesto):raise ValueError("manifest hash mismatch")
    m=json.loads(raw,object_pairs_hook=_pairs,parse_constant=_reject)
    if type(m) is not dict or type(m.get("datasets")) is not list:raise ValueError("invalid manifest")
    entries=m["datasets"]
    if any(type(e) is not dict or type(e.get("id")) is not str for e in entries):raise ValueError("invalid entry")
    ids=[e["id"] for e in entries]
    if len(set(ids))!=len(ids):raise ValueError("duplicate dataset id")
    if dataset_id not in ids:raise ErrorDeDatos("dataset not found")
    e=entries[ids.index(dataset_id)]
    if e.get("uso","ajuste")!="ajuste":raise ValueError("not a calibration dataset")
    rel=e.get("ruta",dataset_id+".csv")
    if type(rel) is not str or not rel or Path(rel).is_absolute() or ".." in Path(rel).parts or "\\" in rel:
        raise ValueError("invalid CSV path")
    path=(root/rel).resolve(strict=True)
    if not path.is_relative_to(root) or path.suffix.lower()!=".csv":raise ValueError("CSV outside root")
    data=_read(path,MAX_CSV)
    data_hash=_sha(data)
    if data_hash!=_anchor(e.get("sha256")):raise ValueError("CSV hash mismatch")
    n=e.get("filas")
    cal,res=e.get("calibracion"),e.get("reservado")
    if type(n) is not int or not 3<=n<=MAX_ROWS or type(cal) is not list or type(res) is not list or not cal or not res:
        raise ValueError("invalid partition")
    if len(cal)+len(res)!=n or any(type(i) is not int for i in cal+res) or sorted(cal+res)!=list(range(n)):
        raise ValueError("partition must cover exactly once")
    variables=e.get("variables");observables=e.get("observables");units=e.get("unidades")
    if any(type(v) is not list or not v or any(type(k) is not str or not k for k in v) or len(set(v))!=len(v) for v in (variables,observables)):
        raise ValueError("invalid column declarations")
    if set(variables)&set(observables) or type(units) is not dict:raise ValueError("ambiguous columns")
    if type(modelo) is not dict or type(modelo.get("familia")) is not str:raise ValueError("invalid model")
    family=modelo["familia"]
    if family=="lineal":
        if set(modelo)!={"familia","variables","observable","intercepto"} or type(modelo["intercepto"]) is not bool:
            raise ValueError("invalid linear model")
        names=modelo["variables"]
        if type(names) is not list or not 1<=len(names)<=63 or any(type(k) is not str for k in names) or len(set(names))!=len(names):
            raise ValueError("invalid linear variables")
    elif family=="chebyshev":
        if set(modelo)!={"familia","variable","observable","grado","dominio"}:
            raise ValueError("invalid Chebyshev model")
        names=[modelo["variable"]]
        deg=modelo["grado"];dom=modelo["dominio"]
        if type(names[0]) is not str or type(deg) is not int or not 0<=deg<=32 or type(dom) is not list or len(dom)!=2 or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e100 for v in dom) or not dom[0]<dom[1]:
            raise ValueError("invalid degree or domain")
    elif family=="no_lineal":
        from .orquestador_no_lineal import validar_modelo
        if set(modelo)!={"familia","modelo","variable","observable","inicial","dominio"} or type(modelo["variable"]) is not str:
            raise ValueError("invalid nonlinear model")
        terms=list(validar_modelo(modelo["modelo"],modelo["inicial"]))
        names=[modelo["variable"]];dom=modelo["dominio"]
        if type(dom) is not list or len(dom)!=2 or any(type(v) not in (int,float) or not math.isfinite(v) for v in dom) or not 0<=dom[0]<dom[1]<=1e6:
            raise ValueError("invalid nonlinear domain")
    else:raise ValueError("unsupported design family")
    obs=modelo["observable"]
    if type(obs) is not str or obs not in observables or any(k not in variables for k in names):
        raise ValueError("model columns not declared")
    if any(type(units.get(k)) is not str or not units[k].strip() for k in names+[obs]):
        raise ValueError("units required")
    reader=csv.reader(io.StringIO(data.decode("utf-8"),newline=""),strict=True)
    header=next(reader,[])
    if not header or len(set(header))!=len(header) or not set(names+[obs]).issubset(header):
        raise ValueError("invalid CSV header")
    # Read immutable bytes once. Only parse selected calibration cells for
    # model construction; reserved values never enter the fitting envelope.
    pos={k:header.index(k) for k in names+[obs]}
    wanted=set(cal);selected={};count=0
    for i,row in enumerate(reader):
        if i>=n or len(row)!=len(header):raise ValueError("CSV shape mismatch")
        count+=1
        if i in wanted:
            v=[float(row[pos[k]]) for k in names+[obs]]
            if not all(math.isfinite(x) for x in v):raise ValueError("nonfinite calibration")
            selected[i]=v
    if count!=n:raise ValueError("CSV count mismatch")
    a=np.asarray([selected[i] for i in cal],dtype=float)
    x,y=a[:,:-1],a[:,-1]
    if family=="lineal":
        design=np.column_stack((np.ones(len(cal)),x)) if modelo["intercepto"] else x
        terms=(["1"] if modelo["intercepto"] else [])+names
    elif family=="chebyshev":
        lo,hi=dom
        if np.any(x[:,0]<lo) or np.any(x[:,0]>hi):raise ValueError("calibration outside model domain")
        design=np.polynomial.chebyshev.chebvander((2*x[:,0]-(hi+lo))/(hi-lo),deg)
        terms=[f"T{i}" for i in range(deg+1)]
    if family=="no_lineal":
        if np.any(x[:,0]<dom[0]) or np.any(x[:,0]>dom[1]):raise ValueError("calibration outside model domain")
        request={"perfil":PROFILE,"operacion":"ajuste_no_lineal",
            "entrada":{"familia":modelo["modelo"],"x_calibracion":x[:,0].tolist(),
                       "observado_calibracion":y.tolist(),"inicial":modelo["inicial"]},
            "presupuesto":presupuesto}
    else:
        request={"perfil":PROFILE,"operacion":"ajuste_lineal",
                 "entrada":{"matriz_calibracion":design.tolist(),"observado_calibracion":y.tolist()},
                 "presupuesto":presupuesto}
    request,request_hash=normalizar(request)
    plan={"perfil":"osl-dataset-plan-v1","dataset_id":dataset_id,"sha256_manifiesto":sha256_manifiesto,
          "sha256_csv":data_hash,"sha256_particion":_digest({"calibracion":cal,"reservado":res}),
          "modelo":modelo,"unidades":{k:units[k] for k in names+[obs]},"terminos":terms,
          "filas_calibracion":len(cal),"filas_reservadas":len(res),
          "sha256_solicitud":request_hash,"presupuesto":request["presupuesto"]}
    plan=json.loads(json.dumps(plan,allow_nan=False))
    return {"plan":plan,"sha256_plan":_digest(plan),"solicitud":request}

def ejecutar_desde_manifiesto(raiz,dataset_id,sha256_manifiesto,modelo,presupuesto,sha256_plan):
    """Require a previously recorded plan digest; never manufacture it here."""
    p=preparar(raiz,dataset_id,sha256_manifiesto,modelo,presupuesto)
    if p["sha256_plan"]!=_anchor(sha256_plan):raise ValueError("plan hash mismatch")
    r=ejecutar(p["solicitud"])
    return {"perfil":"osl-dataset-execution-v1","sha256_plan":p["sha256_plan"],"plan":p["plan"],
            "resultado_motor":r,"integridad":"HASHES_VERIFICADOS",
            "preregistro_temporal":"NO_ACREDITADO","veredicto_cientifico":"NO_EMITIDO"}


def preparar_diagnostico(raiz,dataset_id,sha256_manifiesto,modelo,presupuesto,*,orden_secuencial_declarado=False):
    """Separate anchored diagnostic plan; no nonlinear or reserved observations."""
    if type(orden_secuencial_declarado) is not bool:raise ValueError("invalid order declaration")
    p=preparar(raiz,dataset_id,sha256_manifiesto,modelo,presupuesto)
    s=p["solicitud"]
    if s["operacion"]!="ajuste_lineal":raise ValueError("OLS diagnostics require linear design")
    s["operacion"]="diagnostico_lineal"
    s["entrada"]["orden_secuencial_declarado"]=orden_secuencial_declarado
    s,h=normalizar(s)
    plan={**p["plan"],"perfil":"osl-diagnostic-plan-v1","sha256_solicitud":h,
          "orden_secuencial_declarado":orden_secuencial_declarado}
    return {"plan":plan,"sha256_plan":_digest(plan),"solicitud":s}

def diagnosticar_desde_manifiesto(raiz,dataset_id,sha256_manifiesto,modelo,presupuesto,sha256_plan,*,orden_secuencial_declarado=False):
    p=preparar_diagnostico(raiz,dataset_id,sha256_manifiesto,modelo,presupuesto,
                         orden_secuencial_declarado=orden_secuencial_declarado)
    if p["sha256_plan"]!=_anchor(sha256_plan):raise ValueError("diagnostic plan hash mismatch")
    return {"perfil":"osl-dataset-execution-v1","sha256_plan":p["sha256_plan"],"plan":p["plan"],
            "resultado_motor":ejecutar(p["solicitud"]),"integridad":"HASHES_VERIFICADOS",
            "preregistro_temporal":"NO_ACREDITADO","veredicto_cientifico":"NO_EMITIDO"}
