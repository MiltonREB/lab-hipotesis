"""M07.1a: replay Filip calibration using archived evidence, no reserved input."""
import csv,hashlib,io,json,math,sys,zipfile
from pathlib import Path
import numpy as np
from lab.orquestacion import PROFILE,ejecutar
EXPECTED="0bdb172a71bc73026a5e65a274ed0afd5f78e17f3ab85964bed4224f58be9fef"

def replay(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED:raise ValueError("archive identity mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.testzip() is not None:raise ValueError("CRC mismatch")
        names=z.namelist()
        if len(set(names))!=len(names):raise ValueError("duplicate members")
        hashes={}
        for line in z.read("SHA256SUMS").decode().splitlines():
            h,n=line.split("  ",1)
            if n in hashes:raise ValueError("duplicate manifest entry")
            hashes[n]=h
        if set(hashes)!={n for n in names if not n.endswith("/") and n!="SHA256SUMS"}:raise ValueError("inventory mismatch")
        for n,h in hashes.items():
            if hashlib.sha256(z.read(n)).hexdigest()!=h:raise ValueError("internal hash mismatch")
        rows=list(csv.DictReader(io.StringIO(z.read("datos/filip.csv").decode())))
        d=json.loads(z.read("datos/manifiesto.json"))["datasets"][0]
        old=json.loads(z.read("resumen_piloto.json"))
    cal,res=d["calibracion"],d["reservado"]
    if len(rows)!=82 or len(cal)!=49 or len(res)!=33 or sorted(cal+res)!=list(range(82)):
        raise ValueError("partition mismatch")
    x=np.array([float(r["x"]) for r in rows]); y=np.array([float(r["y"]) for r in rows])
    out=[]
    for degree in (5,7,10,12,16):
        design=np.polynomial.chebyshev.chebvander((x+6.)/3.,degree)
        req={"perfil":PROFILE,"operacion":"ajuste_lineal",
             "entrada":{"matriz_calibracion":design[cal].tolist(),"observado_calibracion":y[cal].tolist()},
             "presupuesto":{"max_ajustes":2,"segundos":30}}
        r=ejecutar(req)
        if r["estado"]!="VERIFICADO_NUMERICAMENTE":raise ValueError("fit not verified: "+str(r))
        coef=np.array(r["resultado"]["coeficientes"])
        # Independent evaluation outside the fit request. Not a new blind test.
        rmse=float(np.sqrt(np.mean((design[res]@coef-y[res])**2)))
        reference=old["modelos"][str(degree)]["rmse_reservado"]
        rel=abs(rmse-reference)/reference
        if not math.isclose(rmse,reference,rel_tol=1e-8,abs_tol=1e-12):
            raise ValueError("reserved error does not reproduce historical result")
        out.append({"grado":degree,"estado":r["estado"],"sha256_solicitud":r["sha256_solicitud"],
            "rmse_reservado":rmse,"referencia":reference,"error_relativo":rel,
            "ajustes":r["ajustes_ejecutados"],"resultado":r["resultado"]})
    return {"estado":"PASS_REPLAY_NUMERICO","sha256_zip":EXPECTED,"hashes_internos":len(hashes),
            "modelos":out,"max_error_relativo_rmse":max(m["error_relativo"] for m in out),
            "veredicto_historico":old["veredicto"]["estado"],"veredicto_nuevo":"NO_EMITIDO",
            "alcance":"Replay de calibracion y comprobacion separada del reservado; no nueva validacion ciega."}

if __name__=="__main__":print(json.dumps(replay(sys.argv[1]),indent=2,allow_nan=False))
