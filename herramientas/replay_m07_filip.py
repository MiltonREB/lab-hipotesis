"""M07.1b: replay Filip via a pinned manifest and calibration-only plan."""
import csv,hashlib,io,json,math,sys,zipfile,tempfile
from pathlib import Path
import numpy as np
from lab.orquestador_manifiesto import preparar,ejecutar_desde_manifiesto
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
        csv_raw=z.read("datos/filip.csv"); manifest_raw=z.read("datos/manifiesto.json")
        rows=list(csv.DictReader(io.StringIO(csv_raw.decode())))
        d=json.loads(manifest_raw)["datasets"][0]
        old=json.loads(z.read("resumen_piloto.json"))
    cal,res=d["calibracion"],d["reservado"]
    if len(rows)!=82 or len(cal)!=49 or len(res)!=33 or sorted(cal+res)!=list(range(82)):
        raise ValueError("partition mismatch")
    x=np.array([float(r["x"]) for r in rows]); y=np.array([float(r["y"]) for r in rows])
    out=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/"filip.csv").write_bytes(csv_raw)
        (root/"manifiesto.json").write_bytes(manifest_raw)
        manifest_hash=hashlib.sha256(manifest_raw).hexdigest()
        budget={"max_ajustes":2,"segundos":30}
        for degree in (5,7,10,12,16):
            spec={"familia":"chebyshev","variable":"x","observable":"y","grado":degree,"dominio":[-9.,-3.]}
            p=preparar(root,d["id"],manifest_hash,spec,budget)
            if p["plan"]["filas_calibracion"]!=49 or p["plan"]["filas_reservadas"]!=33:
                raise ValueError("bound partition mismatch")
            bound=ejecutar_desde_manifiesto(root,d["id"],manifest_hash,spec,budget,p["sha256_plan"])
            r=bound["resultado_motor"]
            if r["estado"]!="VERIFICADO_NUMERICAMENTE":raise ValueError("fit not verified: "+str(r))
            coef=np.array(r["resultado"]["coeficientes"])
            design=np.polynomial.chebyshev.chebvander((x+6.)/3.,degree)
            rmse=float(np.sqrt(np.mean((design[res]@coef-y[res])**2)))
            reference=old["modelos"][str(degree)]["rmse_reservado"]
            rel=abs(rmse-reference)/reference
            if not math.isclose(rmse,reference,rel_tol=1e-8,abs_tol=1e-12):
                raise ValueError("reserved error does not reproduce historical result")
            out.append({"grado":degree,"estado":r["estado"],"sha256_solicitud":r["sha256_solicitud"],
                "sha256_plan":bound["sha256_plan"],"plan":bound["plan"],
                "rmse_reservado":rmse,"referencia":reference,"error_relativo":rel,
                "ajustes":r["ajustes_ejecutados"],"resultado":r["resultado"]})
    return {"estado":"PASS_REPLAY_NUMERICO","sha256_zip":EXPECTED,"hashes_internos":len(hashes),
            "modelos":out,"max_error_relativo_rmse":max(m["error_relativo"] for m in out),
            "veredicto_historico":old["veredicto"]["estado"],"veredicto_nuevo":"NO_EMITIDO",
            "alcance":"Replay con hashes de manifiesto y plan; no anterioridad temporal ni nueva validacion ciega."}

if __name__=="__main__":print(json.dumps(replay(sys.argv[1]),indent=2,allow_nan=False))
