"""External retrospective NIST trials; reuse OSL evaluator with corrected O01."""
import argparse
import csv
import hashlib
import json
import math
import time
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from lab.contrato import Modelo,Hipotesis,Dominio,Parametro
from lab.datos import Manifiesto
from lab.evaluador import evaluar_hipotesis
from lab.preregistro import sellar
from lab.panel import generar_panel

BASE="https://www.itl.nist.gov/div898/strd/"
CASES={
    "Norris":{"family":"lls","n":36,"bounds":[0.,1000.],"scale":1000.,
              "model":"linear","base":"identity","alt":"origin",
              "cert":[-.262323073774029,1.00211681802045],"sse":26.6173985294224,
              "subject":"Calibracion de monitores de ozono"},
    "Pontius":{"family":"lls","n":40,"bounds":[0.,3000000.],"scale":1000000.,
               "model":"quadratic","base":"linear","alt":"cubic",
               "cert":[.673565789473684e-3,.732059160401003e-6,-.316081871345029e-14],
               "sse":.155761768796992e-5,"subject":"Calibracion de celdas de carga"},
    "Misra1a":{"family":"nls","n":14,"bounds":[0.,800.],"scale":1.,
               "model":"saturation","base":"origin","alt":"rational",
               "cert":[238.94212918,.00055015643181],"sse":.12455138894,
               "subject":"Adsorcion monomolecular en investigacion dental"},
}
POWERS={"origin":(1,),"linear":(0,1),"quadratic":(0,1,2),"cubic":(0,1,2,3)}

class FitModel(Modelo):
    observables=("y",)
    requiere=("x",)
    version="1.0.0"
    def __init__(self,name,kind,scale):
        self.id=name
        self.nombre=kind
        self.supuestos="Modelo declarado antes del ajuste; calibracion por minimos cuadrados."
        self.kind=kind
        self.scale=scale
        if kind in POWERS:
            self.PARAMETROS=tuple(Parametro("b"+str(k),0.0,"unidad_y",False) for k in POWERS[kind])
        elif kind=="identity":
            self.PARAMETROS=()
        elif kind in ("saturation","rational"):
            self.PARAMETROS=(Parametro("b1",250.,"unidad_y",False),
                             Parametro("b2",.0005,"1/unidad_x",False))
        else:
            raise ValueError("unknown model")
    def design(self,x):
        return np.column_stack([(x/self.scale)**k for k in POWERS[self.kind]])
    def predecir(self,v,p):
        x=np.asarray(v["x"],dtype=float)
        if self.kind=="identity":
            y=x.copy()
        elif self.kind in POWERS:
            y=self.design(x)@np.array([p["b"+str(k)] for k in POWERS[self.kind]])
        elif self.kind=="saturation":
            y=-p["b1"]*np.expm1(-p["b2"]*x)
        else:
            y=p["b1"]*p["b2"]*x/(1+p["b2"]*x)
        return {"y":y}
    def ajustar(self,v,y,p):
        if self.kind=="identity": return {}
        if self.kind in POWERS:
            a=self.design(np.asarray(v["x"],float))
            b,_,rank,_=np.linalg.lstsq(a,y,rcond=None)
            if rank!=a.shape[1]: raise ValueError("rank deficient calibration")
            return dict(zip(("b"+str(k) for k in POWERS[self.kind]),map(float,b)))
        keys=("b1","b2")
        fit=least_squares(lambda q:self.predecir(v,dict(zip(keys,q)))["y"]-y,
            [p[k] for k in keys],bounds=(1e-12,np.inf),x_scale="jac",
            ftol=1e-12,xtol=1e-12,gtol=1e-12,max_nfev=4000)
        if not fit.success or not np.all(np.isfinite(fit.x)):
            raise ValueError("nonlinear fit failed")
        return dict(zip(keys,map(float,fit.x)))
    def raw_coefficients(self,p):
        if self.kind in POWERS:
            return [p["b"+str(k)]/self.scale**k for k in POWERS[self.kind]]
        return [p["b1"],p["b2"]]

class Trial(Hipotesis):
    version="1.0.0"
    observables=("y",)
    requiere=("x",)
    observable_objetivo="y"
    unidad_observable="unidad_tabla_y"
    metrica="rmse"
    umbral_mejora=.10
    factor_diferenciacion=1.
    incertidumbre_declarada=float("nan")
    semilla=2026
    def __init__(self,name):
        c=CASES[name]
        self.id=self.dataset_id="nist_"+name.lower()
        self.nombre=c["subject"]
        self.model=FitModel(self.id+"_model",c["model"],c["scale"])
        self.PARAMETROS=self.model.PARAMETROS
        self.baseline=FitModel(self.id+"_baseline",c["base"],c["scale"])
        self.baselines_alternativos=(FitModel(self.id+"_alternative",c["alt"],c["scale"]),)
        self.enunciado=f"El modelo {c['model']} reduce RMSE reservado al menos 10% frente a {c['base']}."
        self.prediccion_diferenciadora="Diferencia numerica frente al baseline; T03 conserva su umbral original."
        self.dominio=Dominio("Rango de referencia de la tabla publica",
            {"x":tuple(c["bounds"])},("Estudio retrospectivo, no ciego.",
            "Particion por filas; posibles repeticiones no independientes.",
            "Sin incertidumbre instrumental publicada ni holdout externo."))
    def predecir(self,v,p):
        return self.model.predecir(v,p)
    def ajustar(self,v,y,p):
        return self.model.ajustar(v,y,p)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):
    p.write_text(json.dumps(v,indent=2,ensure_ascii=False,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
def parse(raw,c):
    lines=raw.decode("ascii").splitlines()
    start=next(i for i,line in enumerate(lines) if line.split()==["Data:","y","x"])
    rows=[]
    for line in lines[start+1:]:
        if not line.strip(): continue
        y,x=map(float,line.split())
        if not(math.isfinite(x) and math.isfinite(y) and c["bounds"][0]<=x<=c["bounds"][1]):
            raise ValueError("unexpected data")
        rows.append((x,y))
    if len(rows)!=c["n"]: raise ValueError("unexpected row count")
    return rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument("name",choices=sorted(CASES));p.add_argument("raw",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args()
    c=CASES[a.name];h=Trial(a.name)
    a.out.mkdir(parents=True,exist_ok=False)
    original=a.out/(a.name+".dat")
    original.write_bytes(a.raw.read_bytes())
    rows=parse(original.read_bytes(),c)
    source=BASE+c["family"]+"/data/LINKS/DATA/"+a.name+".dat"
    data=a.out/"datos";data.mkdir()
    dest=data/(a.name+".csv")
    with dest.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(["x","y"]);w.writerows(rows)
    n=len(rows);cut=round(.6*n)
    order=np.random.default_rng(h.semilla).permutation(n)
    cal=sorted(map(int,order[:cut]));res=sorted(map(int,order[cut:]))
    entry={"id":h.dataset_id,"ruta":dest.name,"sha256":sha(dest),"filas":n,
        "origen":"publicado","generado_por":"piloto NIST campana 01","descripcion":h.nombre,
        "procedencia":source,"variables":["x"],"observables":["y"],
        "unidades":{"x":"unidad_tabla_x","y":"unidad_tabla_y"},
        "calibracion":cal,"reservado":res,"ruido":{},"incertidumbres":{},
        "notas":"Particion por filas; sin incertidumbre instrumental; retrospectivo.",
        "particion":{"semilla":h.semilla,"fraccion_calibracion":.6}}
    dump(data/"manifiesto.json",{"version":1,"datasets":[entry]})
    manifest=Manifiesto.desde_directorio(data)
    if h.problemas_de_contrato(): raise ValueError(h.problemas_de_contrato())
    d=manifest.cargar(h.dataset_id);d.exigir_integridad()
    results=a.out/"resultados"
    seal=sellar(h,results,tardio=False)
    print("Sello",seal.firma_sha256,flush=True)
    time.sleep(61)
    r=evaluar_hipotesis(h,manifest,results,sellar_si_falta=False,
                       remuestreos=2000,particiones=5,sensibilidad_bootstrap=True)
    generar_panel(results,a.out/"panel")
    # Numerical accuracy on the full public table is separate from predictive assessment.
    full=d.variables_de(None,("x",));y=d.observado("y")
    fitted=h.ajustar(full,y,h.valores_iniciales())
    coeff=h.model.raw_coefficients(fitted)
    sse=float(np.sum((h.predecir(full,fitted)["y"]-y)**2))
    sse_error=abs(sse-c["sse"])/c["sse"]
    coeff_error=max(abs(v-w)/abs(w) for v,w in zip(coeff,c["cert"]))
    verified=sse_error<=1e-7 and coeff_error<=1e-5
    summary={"dataset":a.name,"source":source,"sha256_original":sha(original),
        "sha256_csv":sha(dest),"n":n,"calibracion":len(cal),"reservado":len(res),
        "veredicto":r.veredicto.como_dict(),
        "pruebas":[{"codigo":t.codigo,"estado":t.estado,"detalle":t.detalle} for t in r.pruebas],
        "comparacion":r.datos["comparacion"],"verificaciones":r.datos["verificaciones"],
        "nist_full_fit":{"coeficientes":coeff,"referencia":c["cert"],"sse":sse,
            "sse_referencia":c["sse"],"error_relativo_sse":sse_error,
            "max_error_relativo_coef":coeff_error,"estado":"PASS" if verified else "FAIL"},
        "limites":["Retrospectivo; no ensayo ciego.","Bootstrap por filas, no por bloques dependientes.",
                   "Sin incertidumbre instrumental ni holdout externo.","NIST no certifica OSL."]}
    dump(a.out/"resumen_piloto.json",summary)
    print(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False),flush=True)
    hashes=[f"{sha(f)}  {f.relative_to(a.out).as_posix()}" for f in sorted(a.out.rglob("*")) if f.is_file()]
    (a.out/"SHA256SUMS").write_text("\n".join(hashes)+"\n",encoding="utf-8")
    if not verified: raise ValueError("NIST numerical benchmark outside declared tolerance")

if __name__=="__main__": main()
