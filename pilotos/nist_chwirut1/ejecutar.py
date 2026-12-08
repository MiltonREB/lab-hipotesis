"""Pilot runner: freeze dataset, preregister, execute unmodified RC1 evaluator."""
from pathlib import Path
import argparse,csv,hashlib,json,time,math
import numpy as np
from lab.datos import Manifiesto
from lab.preregistro import sellar
from lab.evaluador import evaluar_hipotesis
from lab.panel import generar_panel
from pilotos.nist_chwirut1.hipotesis import Chwirut,Exponencial,ExponencialOffset

SOURCE="https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Chwirut1.dat"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v): p.write_text(json.dumps(v,indent=2,ensure_ascii=False,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("raw",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    raw=a.raw.read_bytes()
    (a.out/"Chwirut1.dat").write_bytes(raw)
    lines=raw.decode("ascii").splitlines()
    start=next(i for i,line in enumerate(lines) if line.split()==["Data:","y","x"])
    rows=[]
    for line in lines[start+1:]:
        if not line.strip(): continue
        y,x=map(float,line.split())
        if not (math.isfinite(x) and math.isfinite(y) and 0.5<=x<=6.0):
            raise ValueError("unexpected observation")
        rows.append((x,y))
    if len(rows)!=214: raise ValueError("unexpected row count")
    data=a.out/"datos";data.mkdir()
    dest=data/"chwirut1.csv"
    with dest.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(["distancia","respuesta"]);w.writerows(rows)
    order=np.random.default_rng(2026).permutation(len(rows))
    cal=sorted(map(int,order[:128]));res=sorted(map(int,order[128:]))
    entry={"id":"nist_chwirut1","ruta":dest.name,"sha256":sha(dest),"filas":214,
           "origen":"publicado","generado_por":"pilotos/nist_chwirut1/ejecutar.py",
           "descripcion":"Chwirut1, calibracion ultrasonica NIST","procedencia":SOURCE,
           "variables":["distancia"],"observables":["respuesta"],
           "unidades":{"distancia":"unidad_tabla_x","respuesta":"unidad_tabla_y"},
           "calibracion":cal,"reservado":res,"ruido":{},"incertidumbres":{},
           "notas":"Particion aleatoria por filas; unidades fisicas e incertidumbre instrumental no especificadas. No es un ensayo ciego.",
           "particion":{"semilla":2026,"fraccion_calibracion":0.6}}
    dump(data/"manifiesto.json",{"version":1,"datasets":[entry]})
    h=Chwirut();manifest=Manifiesto.desde_directorio(data)
    if h.problemas_de_contrato(): raise ValueError(h.problemas_de_contrato())
    d=manifest.cargar(h.dataset_id);d.exigir_integridad()
    results=a.out/"resultados"
    seal=sellar(h,results,tardio=False)
    print("Sello:",seal.firma_sha256,"; separación reglamentaria 60 s",flush=True)
    time.sleep(61)
    result=evaluar_hipotesis(h,manifest,results,sellar_si_falta=False,
        remuestreos=2000,particiones=5,sensibilidad_bootstrap=True)
    generar_panel(results,a.out/"panel")
    # Independent numerical benchmark, after the held-out evaluation.
    # Full-data fit is NOT used for held-out predictions.
    full=d.variables_de(None,h.requiere);y=d.observado(h.observable_objetivo)
    params=h.ajustar(full,y,h.valores_iniciales())
    certified={"b1":.19027818370,"b2":.0061314004477,"b3":.010530908399}
    sse=float(np.sum((h.predecir(full,params)["respuesta"]-y)**2))
    cert_sse=2384.4771393
    metrics={}
    for m in (h,Exponencial(),ExponencialOffset()):
        vcal=d.variables_de(cal,h.requiere);vtest=d.variables_de(res,h.requiere)
        yy=d.observado(h.observable_objetivo,cal);yt=d.observado(h.observable_objetivo,res)
        fitted=m.ajustar(vcal,yy,m.valores_iniciales())
        metrics[m.id]={"parametros_calibracion":fitted,
            "rmse_calibracion":float(np.sqrt(np.mean((m.predecir(vcal,fitted)["respuesta"]-yy)**2))),
            "rmse_reservado":float(np.sqrt(np.mean((m.predecir(vtest,fitted)["respuesta"]-yt)**2)))}
    summary={"source":SOURCE,"raw_sha256":sha(a.out/"Chwirut1.dat"),"csv_sha256":sha(dest),
             "calibracion":len(cal),"reservado":len(res),"veredicto":result.veredicto.como_dict(),
             "pruebas":[{"codigo":t.codigo,"estado":t.estado,"detalle":t.detalle} for t in result.pruebas],
             "modelos":metrics,"nist_full_fit":{"parametros":params,"certificados":certified,"sse":sse,
                 "sse_certificado":cert_sse,"error_relativo_sse":abs(sse-cert_sse)/cert_sse},
             "limites":["Retrospectivo, no ensayo ciego.","Sin incertidumbre instrumental publicada.","Sin validacion externa independiente.","Unidades de tabla.","Control nulo con escala residual de respaldo del protocolo; no representa incertidumbre instrumental."]}
    dump(a.out/"resumen_piloto.json",summary)
    print(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False))
    hashes=[f"{sha(f)}  {f.relative_to(a.out).as_posix()}" for f in sorted(a.out.rglob("*")) if f.is_file()]
    (a.out/"SHA256SUMS").write_text("\n".join(hashes)+"\n",encoding="utf-8")
if __name__=="__main__": main()
