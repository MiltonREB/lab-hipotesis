"""Retrospective ThermoML water pilot, with explicit uncertainty conversion."""
import argparse,csv,hashlib,json,math,time
from pathlib import Path
import numpy as np
from lab.contrato import Modelo,Hipotesis,Dominio,Parametro
from lab.datos import Manifiesto
from lab.evaluador import evaluar_hipotesis
from lab.preregistro import sellar
from lab.panel import generar_panel
from pilotos.thermoml_agua.inspeccionar import inspect,SOURCES

SHA={"Benedetto":"2ec2acaeea8c3cd752f9a6b391f9df16c736384c0638c7e06c23d66970bd71d3",
"Baltasar":"88bb1decf298964a6f31bac9ebc1ec5026d60191d3b56c83859a11735a8af982",
"Yebra":"4d93313ec67c1a82e2aca03a4d03172fd5d47c74e3780753f7898f6b1a25427e"}
COUNTS={"Benedetto":38,"Baltasar":24,"Yebra":50}
DOMAIN={"T_K":(289.01,334.),"P_MPa":(.1,90.)}
POWERS={"linear":((0,0),(1,0),(0,1)),
"aditivo":((0,0),(1,0),(0,1),(2,0),(0,2)),
"cuadratico":((0,0),(1,0),(0,1),(2,0),(1,1),(0,2))}
K=1.96

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v): p.write_text(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
def vals(row,tag): return [x["value"] for x in row if x["tag"]==tag]
def extract(path,name):
    r=inspect(path,name)
    if r["sha256"]!=SHA[name]: raise ValueError("source hash changed")
    d=r["datasets"][0]
    if not any(vals(c,"sStandardInChI") == ["InChI=1S/H2O/h1H2"] for c in r["compound_metadata"]):
        raise ValueError("compound is not confirmed H2O")
    if vals(d["properties"],"ePropName")!=["Speed of sound, m/s"] or vals(d["properties"],"nCombUncertLevOfConfid")!=["95"]:
        raise ValueError("property or confidence changed")
    mapping={}
    for v in d["variables"]:
        n=vals(v,"nVarNumber")[0]
        if vals(v,"eTemperature")==["Temperature, K"]: mapping[n]="T_K"
        elif vals(v,"ePressure")==["Pressure, kPa"]: mapping[n]="P_MPa"
        else: raise ValueError("unexpected variable")
    if set(mapping.values())!=set(DOMAIN): raise ValueError("missing variable")
    out=[]
    for i,row in enumerate(d["rows"]):
        ids=vals(row,"nVarNumber"); vv=vals(row,"nVarValue")
        if len(ids)!=2 or len(vv)!=2 or set(ids)!=set(mapping): raise ValueError("unexpected row variables")
        v={mapping[k]:float(x) for k,x in zip(ids,vv)}
        v["P_MPa"]/=1000
        if vals(row,"nPropNumber")!=["1"] or vals(row,"nCombUncertAssessNum")!=["1"]: raise ValueError("unexpected property assessment")
        y,=map(float,vals(row,"nPropValue")); U,=map(float,vals(row,"nCombExpandUncertValue"))
        if not all(map(math.isfinite,[*v.values(),y,U])) or U<=0 or y<=0: raise ValueError("invalid numeric values")
        if all(lo<=v[k]<=hi for k,(lo,hi) in DOMAIN.items()):
            out.append([i,v["T_K"],v["P_MPa"],y,U,U/K])
    if len(out)!=COUNTS[name]: raise ValueError("domain count changed")
    return out

class Polynomial(Modelo):
    version="1.0.0"; observables=("c_ms",); requiere=("T_K","P_MPa")
    supuestos="Polinomio local, no ecuacion de estado; variables centradas y escaladas."
    def __init__(self,kind):
        self.kind=kind;self.id="agua_"+kind;self.nombre=kind
        self.PARAMETROS=tuple(Parametro(f"b{i}{j}",1500. if i==j==0 else 0.,"m/s",False) for i,j in POWERS[kind])
    def design(self,v):
        t=(np.asarray(v["T_K"])-310.)/25.
        p=(np.asarray(v["P_MPa"])-45.)/45.
        return np.column_stack([t**i*p**j for i,j in POWERS[self.kind]])
    def predecir(self,v,p):
        return {"c_ms":self.design(v)@np.array([p[f"b{i}{j}"] for i,j in POWERS[self.kind]])}
    def ajustar(self,v,y,p):
        x=self.design(v);a,_,rank,_=np.linalg.lstsq(x,y,rcond=None)
        if rank!=x.shape[1]: raise ValueError("rank deficient")
        return {f"b{i}{j}":float(b) for (i,j),b in zip(POWERS[self.kind],a)}

class Water(Hipotesis):
    id="thermoml_agua_01";nombre="Velocidad del sonido en agua";version="1.0.0"
    observables=("c_ms",);requiere=("T_K","P_MPa")
    enunciado="Un polinomio cuadratico completo reduce el RMSE reservado al menos 10% frente a una aproximacion lineal."
    prediccion_diferenciadora="Curvatura e interaccion de temperatura y presion; evaluacion T03."
    dominio=Dominio("Region comun de las fuentes publicadas",DOMAIN,("Retrospectivo; no ensayo ciego.",
        "Incertidumbre estandar aproximada U/1.96, distribucion normal asumida.",
        "Independencia metrologica no certificada; mediciones por series posiblemente dependientes.",
        "Polinomio local, sin extrapolacion ni pretension de ecuacion de estado."))
    observable_objetivo="c_ms";unidad_observable="m/s"
    dataset_id="benedetto";dataset_validacion="baltasar"
    baseline=Polynomial("linear");baselines_alternativos=(Polynomial("aditivo"),)
    metrica="rmse";umbral_mejora=.10;factor_diferenciacion=1.;semilla=2026
    incertidumbre_declarada=float("nan")
    model=Polynomial("cuadratico");PARAMETROS=model.PARAMETROS
    def predecir(self,v,p): return self.model.predecir(v,p)
    def ajustar(self,v,y,p): return self.model.ajustar(v,y,p)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("sources",type=Path);ap.add_argument("out",type=Path);a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=False);data=a.out/"datos";data.mkdir();original=a.out/"fuentes";original.mkdir()
    h=Water();entries=[]
    for name in SHA:
        src=a.sources/(name+".xml");rows=extract(src,name)
        (original/src.name).write_bytes(src.read_bytes())
        dest=data/(name.lower()+".csv")
        with dest.open("w",newline="",encoding="utf-8") as f:
            w=csv.writer(f,lineterminator="\n");w.writerow(["fila_original","T_K","P_MPa","c_ms","U95_ms","u_c_ms"]);w.writerows(rows)
        entry={"id":name.lower(),"ruta":dest.name,"sha256":sha(dest),"filas":len(rows),
          "origen":"publicado","generado_por":"ThermoML piloto agua 01","descripcion":name,
          "procedencia":"https://trc.nist.gov/ThermoML/"+SOURCES[name][0]+".xml",
          "variables":list(h.requiere),"observables":["c_ms"],"unidades":{"T_K":"K","P_MPa":"MPa","c_ms":"m/s"},
          "ruido":{"c_ms":float(np.sqrt(np.mean(np.array(rows)[:,5]**2)))},
          "incertidumbres":{"c_ms":"u_c_ms"},"notas":"U95 original conservada, u=U95/1.96 bajo aproximacion normal."}
        if name=="Benedetto":
            order=np.random.default_rng(2026).permutation(len(rows));cut=round(.6*len(rows))
            entry.update(calibracion=sorted(map(int,order[:cut])),reservado=sorted(map(int,order[cut:])))
        else: entry["uso"]="validacion_externa"
        entries.append(entry)
    dump(data/"manifiesto.json",{"version":1,"datasets":entries})
    m=Manifiesto.desde_directorio(data)
    for id in m.ids: m.cargar(id).exigir_integridad()
    if h.problemas_de_contrato(): raise ValueError(h.problemas_de_contrato())
    results=a.out/"resultados";seal=sellar(h,results,tardio=False)
    print("Sello",seal.firma_sha256,flush=True);time.sleep(61)
    r=evaluar_hipotesis(h,m,results,sellar_si_falta=False,remuestreos=2000,
                       particiones=5,sensibilidad_bootstrap=True)
    generar_panel(results,a.out/"panel")
    train=m.cargar("benedetto");vc=train.variables_de(train.calibracion,h.requiere);yc=train.observado("c_ms",train.calibracion)
    models=(h.model,h.baseline,*h.baselines_alternativos)
    fitted={x.id:x.ajustar(vc,yc,x.valores_iniciales()) for x in models}
    metrics={}
    for name in m.ids:
        d=m.cargar(name);ids=d.reservado if name=="benedetto" else None
        v=d.variables_de(ids,h.requiere);y=d.observado("c_ms",ids)
        u=d.matriz(["u_c_ms"],ids)["u_c_ms"]
        metrics[name]={}
        for x in models:
            err=x.predecir(v,fitted[x.id])["c_ms"]-y
            metrics[name][x.id]={"rmse":float(np.sqrt(np.mean(err**2))),
                "media_residuo":float(np.mean(err)),"rms_normalizado":float(np.sqrt(np.mean((err/u)**2))),
                "rms_normalizado_k2":float(np.sqrt(np.mean((err/(u*K/2.))**2)))}
    o=next(x for x in r.datos["verificaciones"] if x["codigo"]=="O04")
    if o["estado"]!="EJECUTADA": raise ValueError("O04 not executed")
    for key,model in (("error_hipotesis",h.model),("error_baseline",h.baseline)):
        if not math.isclose(o["evidencia"][key],metrics["baltasar"][model.id]["rmse"],rel_tol=1e-12,abs_tol=1e-12):
            raise ValueError("O04 mismatch with fixed calibrated models")
    summary={"sources_sha256":SHA,"counts":COUNTS,"domain":DOMAIN,"k_assumed":K,
        "calibracion":len(train.calibracion),"reservado":len(train.reservado),
        "veredicto":r.veredicto.como_dict(),"pruebas":[t.como_dict() for t in r.pruebas],
        "comparacion":r.datos["comparacion"],"verificaciones":r.datos["verificaciones"],
        "metricas_externas_y_reservado":metrics,"parametros_calibrados":fitted,
        "limites":["Datos publicos retrospectivos; no cegamiento.","O04 evalua Baltasar; Yebra solo contraste descriptivo y calibracion de referencia compartida posible.",
                   "Conversion de incertidumbre condicional; no independencia metrologica certificada.",
                   "Particion y bootstrap por filas; dependencia de series no modelada.",
                   "RMS normalizado descriptivo; no chi-cuadrado reducido ni prueba de cobertura."]}
    dump(a.out/"resumen_piloto.json",summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False),flush=True)
    hashes=[f"{sha(p)}  {p.relative_to(a.out).as_posix()}" for p in sorted(a.out.rglob("*")) if p.is_file()]
    (a.out/"SHA256SUMS").write_text("\n".join(hashes)+"\n",encoding="utf-8")
if __name__=="__main__":main()
