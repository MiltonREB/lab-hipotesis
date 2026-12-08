"""Replay exact archived Chwirut1 and Misra1a data via M07.1c."""
import csv,hashlib,io,json,math,sys,tempfile,zipfile
from pathlib import Path
import numpy as np
from lab.orquestador_manifiesto import preparar,ejecutar_desde_manifiesto
from lab.orquestador_no_lineal import predecir

CASES={
"Chwirut1":{"digest":"779cf92ffff8cc0fd9916f28fce75ff8e87339837dc782656543a166d4c103bb","n":214,"cal":128,"res":86,"domain":[.5,6.],
 "models":[("exponencial_racional",{"b1":.1,"b2":.01,"b3":.02},"nist_chwirut1"),("exponencial",{"A":100.,"k":.5},"nist_exp_baseline"),("exponencial_offset",{"A":100.,"k":.5,"C":1.},"nist_exp_offset")]},
"Misra1a":{"digest":"9dd11c4c0b8fdec32ffce7ff21263bab626180af18144441295ca13c5bb6eb1b","n":14,"cal":8,"res":6,"domain":[0.,800.],
 "models":[("saturacion_exponencial",{"b1":250.,"b2":.0005},"hipotesis"),("saturacion_racional",{"b1":250.,"b2":.0005},"alternativo")]}
}

def sha(b):return hashlib.sha256(b).hexdigest()

def replay(name,path):
    case=CASES[name];raw=Path(path).read_bytes()
    if sha(raw)!=case["digest"]:raise ValueError("archive hash mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.testzip() is not None or len(set(z.namelist()))!=len(z.namelist()):raise ValueError("archive integrity")
        hashes={}
        for line in z.read("SHA256SUMS").decode().splitlines():
            h,n=line.split("  ",1)
            if n in hashes:raise ValueError("duplicate manifest")
            hashes[n]=h
        if set(hashes)!={n for n in z.namelist() if not n.endswith("/") and n!="SHA256SUMS"}:raise ValueError("inventory mismatch")
        for n,h in hashes.items():
            if sha(z.read(n))!=h:raise ValueError("internal hash mismatch")
        mr=z.read("datos/manifiesto.json");d=json.loads(mr)["datasets"][0]
        filename=d["ruta"]
        if Path(filename).name!=filename:raise ValueError("unexpected CSV name")
        cr=z.read("datos/"+filename);old=json.loads(z.read("resumen_piloto.json"))
    rows=list(csv.DictReader(io.StringIO(cr.decode())))
    cal,res=d["calibracion"],d["reservado"]
    if len(rows)!=case["n"] or len(cal)!=case["cal"] or len(res)!=case["res"] or sorted(cal+res)!=list(range(len(rows))):raise ValueError("partition mismatch")
    xname,=d["variables"];yname,=d["observables"]
    xr=[float(rows[i][xname]) for i in res];yr=np.array([float(rows[i][yname]) for i in res])
    out=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);(root/filename).write_bytes(cr);(root/"manifiesto.json").write_bytes(mr)
        budget={"max_ajustes":2,"segundos":30}
        for f,initial,key in case["models"]:
            spec={"familia":"no_lineal","modelo":f,"variable":xname,"observable":yname,"inicial":initial,"dominio":case["domain"]}
            p=preparar(root,d["id"],sha(mr),spec,budget)
            bound=ejecutar_desde_manifiesto(root,d["id"],sha(mr),spec,budget,p["sha256_plan"])
            r=bound["resultado_motor"]
            if r["estado"]!="VERIFICADO_NUMERICAMENTE":raise ValueError(name+" "+f+" "+json.dumps(r))
            fitted=r["resultado"]["parametros"]
            rmse=float(np.sqrt(np.mean((predecir(f,xr,fitted)-yr)**2)))
            if name=="Chwirut1":reference=old["modelos"][key]["rmse_reservado"]
            elif key=="hipotesis":reference=old["comparacion"]["error_reservado"]["hipotesis"]
            else:reference=next(o for o in old["verificaciones"] if o["codigo"]=="O01")["evidencia"]["resultados"][0]["error"]
            if not math.isclose(rmse,reference,rel_tol=1e-5,abs_tol=1e-8):raise ValueError("historical RMSE mismatch "+name+" "+f+" "+str((rmse,reference)))
            out.append({"familia":f,"estado":r["estado"],"ajustes":r["ajustes_ejecutados"],
                "sha256_plan":bound["sha256_plan"],"rmse_reservado":rmse,"referencia":reference,
                "error_relativo":abs(rmse-reference)/reference,"resultado":r["resultado"]})
    return {"caso":name,"estado":"PASS_REPLAY_NUMERICO","hashes_internos":len(hashes),
        "veredicto_historico":old["veredicto"]["estado"],"veredicto_nuevo":"NO_EMITIDO",
        "modelos":out,"max_error_relativo_rmse":max(x["error_relativo"] for x in out)}

if __name__=="__main__":print(json.dumps(replay(sys.argv[1],sys.argv[2]),indent=2,allow_nan=False))
