"""NIST Filip retrospective: certified fit, held-out complexity and conditioning."""
import argparse,csv,hashlib,json,math,time
from pathlib import Path
import numpy as np
from numpy.polynomial import Chebyshev,Polynomial
from lab.contrato import Modelo,Hipotesis,Dominio,Parametro
from lab.datos import Manifiesto
from lab.evaluador import evaluar_hipotesis
from lab.preregistro import sellar
from lab.panel import generar_panel
from lab.metricas import bootstrap_mejora

SOURCE="https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Filip.dat"
DOMAIN=(-9.,-3.)
DEGREES=(5,7,10,12,16)
CERT=np.array([-1467.48961422980,-2772.17959193342,-2316.37108160893,-1127.97394098372,-354.478233703349,-75.1242017393757,-10.8753180355343,-1.06221498588947,-0.0670191154593408,-0.00246781078275479,-0.0000402962525080404])
SSE=0.000795851382172941

class Poly(Modelo):
    version="1.0.0";observables=("y",);requiere=("x",)
    supuestos="Base Chebyshev sobre dominio fijo, ajuste SVD no ponderado."
    def __init__(self,degree):
        self.degree=degree;self.id=f"filip_g{degree}";self.nombre=self.id
        self.PARAMETROS=tuple(Parametro(f"b{i}",0.,"unidad_tabla_y",False) for i in range(degree+1))
    def design(self,v):
        return np.polynomial.chebyshev.chebvander((np.asarray(v["x"])+6.)/3.,self.degree)
    def predecir(self,v,p):
        return {"y":self.design(v)@np.array([p[f"b{i}"] for i in range(self.degree+1)])}
    def ajustar(self,v,y,p):
        a=self.design(v);b,_,rank,_=np.linalg.lstsq(a,y,rcond=None)
        if rank!=self.degree+1 or not np.all(np.isfinite(b)):raise ValueError("rank or fit invalid")
        return {f"b{i}":float(c) for i,c in enumerate(b)}

class Filip(Hipotesis):
    id="nist_filip";nombre="Complejidad de regresion polinomica Filip";version="1.0.0"
    observables=("y",);requiere=("x",);observable_objetivo="y";unidad_observable="unidad_tabla_y"
    enunciado="Grado 10 reduce RMSE reservado al menos 10% frente al grado 5."
    prediccion_diferenciadora="La curvatura adicional cambia las predicciones; T03 conserva su factor original."
    dominio=Dominio("Rango fijado de la tabla",{"x":DOMAIN},("Retrospectivo; no ensayo ciego.","Unidades de tabla.","Sin incertidumbre instrumental ni holdout externo.","Particion por filas; dependencia de series no modelada."))
    dataset_id="nist_filip";baseline=Poly(5);baselines_alternativos=(Poly(7),Poly(12))
    metrica="rmse";umbral_mejora=.10;factor_diferenciacion=1.;semilla=2026
    incertidumbre_declarada=float("nan");model=Poly(10);PARAMETROS=model.PARAMETROS
    def predecir(self,v,p):return self.model.predecir(v,p)
    def ajustar(self,v,y,p):return self.model.ajustar(v,y,p)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
def main():
    p=argparse.ArgumentParser();p.add_argument("raw",type=Path);p.add_argument("out",type=Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    source=a.out/"Filip.dat";source.write_bytes(a.raw.read_bytes())
    lines=source.read_text(encoding="ascii").splitlines()
    i=next(i for i,s in enumerate(lines) if s.split()==["Data:","y","x"])
    rows=[]
    for line in lines[i+1:]:
        if line.strip():
            y,x=map(float,line.split())
            if not(math.isfinite(x) and math.isfinite(y) and DOMAIN[0]<=x<=DOMAIN[1]):raise ValueError("unexpected observation")
            rows.append((x,y))
    if len(rows)!=82:raise ValueError("wrong count")
    droot=a.out/"datos";droot.mkdir();dest=droot/"filip.csv"
    with dest.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(["x","y"]);w.writerows(rows)
    order=np.random.default_rng(2026).permutation(82);cal=sorted(map(int,order[:49]));res=sorted(map(int,order[49:]))
    entry={"id":"nist_filip","ruta":dest.name,"sha256":sha(dest),"filas":82,"origen":"publicado",
    "generado_por":"pilotos/nist_filip/ejecutar.py","descripcion":"Filip StRD NIST","procedencia":SOURCE,
    "variables":["x"],"observables":["y"],"unidades":{"x":"unidad_tabla_x","y":"unidad_tabla_y"},
    "calibracion":cal,"reservado":res,"ruido":{},"incertidumbres":{},
    "notas":"No incertidumbre instrumental; particion por filas; datos publicos."}
    dump(droot/"manifiesto.json",{"version":1,"datasets":[entry]})
    h=Filip();m=Manifiesto.desde_directorio(droot);d=m.cargar(h.dataset_id);d.exigir_integridad()
    if h.problemas_de_contrato():raise ValueError(h.problemas_de_contrato())
    results=a.out/"resultados";seal=sellar(h,results,tardio=False)
    print("Sello",seal.firma_sha256,flush=True);time.sleep(61)
    r=evaluar_hipotesis(h,m,results,sellar_si_falta=False,remuestreos=2000,particiones=5,sensibilidad_bootstrap=True)
    generar_panel(results,a.out/"panel")
    vc=d.variables_de(cal,h.requiere);vr=d.variables_de(res,h.requiere);yc=d.observado("y",cal);yr=d.observado("y",res)
    metrics={};pred={}
    for degree in DEGREES:
        mod=Poly(degree);params=mod.ajustar(vc,yc,mod.valores_iniciales())
        pc=mod.predecir(vc,params)["y"];pr=mod.predecir(vr,params)["y"];pred[degree]=pr
        metrics[str(degree)]={"parametros":params,"rmse_calibracion":float(np.sqrt(np.mean((pc-yc)**2))),
        "rmse_reservado":float(np.sqrt(np.mean((pr-yr)**2))),"condicion_calibracion":float(np.linalg.cond(mod.design(vc)))}
    for degree in DEGREES:
        if degree!=10:
            metrics[str(degree)]["mejora_g10_vs_modelo"]=bootstrap_mejora(yr,pred[10],pred[degree],metrica="rmse",remuestreos=2000,semilla=2026).como_dict()
    full=d.variables_de(None,h.requiere);y=d.observado("y");x=full["x"];mod=Poly(10)
    p=mod.ajustar(full,y,mod.valores_iniciales());b=np.array([p[f"b{i}"] for i in range(11)])
    coeff=Chebyshev(b,domain=DOMAIN).convert(kind=Polynomial).coef
    sse=float(np.sum((mod.predecir(full,p)["y"]-y)**2))
    raw=np.vander(x,11,increasing=True);q,_,rank,_=np.linalg.lstsq(raw,y,rcond=None)
    raw_sse=float(np.sum((raw@q-y)**2))
    err_sse=abs(sse-SSE)/SSE;err_coef=float(np.max(np.abs((coeff-CERT)/CERT)))
    certified=err_sse<=1e-7 and err_coef<=1e-5
    o=next(v for v in r.datos["verificaciones"] if v["codigo"]=="O01")
    for v,degree in zip(o["evidencia"]["resultados"],(7,12)):
        if not math.isclose(v["error"],metrics[str(degree)]["rmse_reservado"],rel_tol=1e-12):raise ValueError("O01 mismatch")
    summary={"source":SOURCE,"sha256_original":sha(source),"sha256_csv":sha(dest),"n":82,"calibracion":49,"reservado":33,
    "veredicto":r.veredicto.como_dict(),"pruebas":[t.como_dict() for t in r.pruebas],"comparacion":r.datos["comparacion"],
    "verificaciones":r.datos["verificaciones"],"modelos":metrics,"nist_full_fit":{"sse":sse,"sse_certificado":SSE,
    "coeficientes":coeff.tolist(),"referencia":CERT.tolist(),"error_relativo_sse":err_sse,"max_error_relativo_coef":err_coef,
    "condicion_chebyshev":float(np.linalg.cond(mod.design(full))),"condicion_monomios":float(np.linalg.cond(raw)),
    "rango_monomios_lstsq":int(rank),"sse_monomios_lstsq":raw_sse,"estado":"PASS" if certified else "FAIL"},
    "limites":["Grado 16 es diagnostico descriptivo, no baseline vinculante.","IC por filas y comparaciones exploratorias sin correccion familiar.",
    "Sin incertidumbre instrumental ni holdout externo.","No es ensayo ciego ni certificacion NIST de OSL."]}
    dump(a.out/"resumen_piloto.json",summary)
    print(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False),flush=True)
    hashes=[f"{sha(f)}  {f.relative_to(a.out).as_posix()}" for f in sorted(a.out.rglob("*")) if f.is_file()]
    (a.out/"SHA256SUMS").write_text("\n".join(hashes)+"\n",encoding="utf-8")
    if not certified:raise ValueError("certified reference tolerance exceeded")
if __name__=="__main__":main()
