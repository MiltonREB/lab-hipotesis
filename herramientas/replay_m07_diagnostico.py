"""Replay OLS diagnostic route on the pinned Filip archive."""
import hashlib,json,math,sys,tempfile,zipfile,io
from pathlib import Path
from lab.orquestador_manifiesto import preparar_diagnostico,diagnosticar_desde_manifiesto
EXPECTED="0bdb172a71bc73026a5e65a274ed0afd5f78e17f3ab85964bed4224f58be9fef"
def sha(b):return hashlib.sha256(b).hexdigest()
def replay(path):
    raw=Path(path).read_bytes()
    if sha(raw)!=EXPECTED:raise ValueError("archive identity mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.testzip() is not None or len(set(z.namelist()))!=len(z.namelist()):raise ValueError("archive integrity")
        hashes={}
        for line in z.read("SHA256SUMS").decode().splitlines():
            h,n=line.split("  ",1)
            if n in hashes:raise ValueError("duplicate manifest entry")
            hashes[n]=h
        if set(hashes)!={n for n in z.namelist() if not n.endswith("/") and n!="SHA256SUMS"}:raise ValueError("archive inventory")
        for n,h in hashes.items():
            if sha(z.read(n))!=h:raise ValueError("internal hash mismatch")
        mr=z.read("datos/manifiesto.json");cr=z.read("datos/filip.csv")
        ds=json.loads(mr)["datasets"][0]
        historic=json.loads(z.read("resumen_piloto.json"))
    out=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);(root/"manifiesto.json").write_bytes(mr);(root/"filip.csv").write_bytes(cr)
        for deg in (5,7,10,12,16):
            model={"familia":"chebyshev","variable":"x","observable":"y","grado":deg,"dominio":[-9.,-3.]}
            args=(root,ds["id"],sha(mr),model,{"max_ajustes":2,"segundos":30})
            p=preparar_diagnostico(*args)
            if p["plan"]["filas_calibracion"]!=49 or p["plan"]["filas_reservadas"]!=33:raise ValueError("wrong partition")
            result=diagnosticar_desde_manifiesto(*args,p["sha256_plan"])["resultado_motor"]
            if result["estado"]!="DIAGNOSTICO_EMITIDO":raise ValueError(str(result))
            d=result["resultado"]
            ref=historic["modelos"][str(deg)]["rmse_calibracion"]
            rel=abs(d["rmse_calibracion"]-ref)/ref
            if not math.isclose(d["rmse_calibracion"],ref,rel_tol=1e-8,abs_tol=1e-12):raise ValueError("historical RMSE mismatch")
            if d["autocorrelacion"]["estado"]!="NO_EVALUABLE_ORDEN_NO_DECLARADO":raise ValueError("unexpected temporal assumption")
            out.append({"grado":deg,"sha256_plan":p["sha256_plan"],"ajustes":result["ajustes_ejecutados"],
                        "error_relativo_rmse":rel,"referencia_rmse":ref,"diagnostico":d})
    return {"estado":"PASS_REPLAY_DIAGNOSTICO","hashes_internos":len(hashes),"modelos":out,
            "max_error_relativo_rmse":max(x["error_relativo_rmse"] for x in out),
            "veredicto_historico":historic["veredicto"]["estado"],"veredicto_nuevo":"NO_EMITIDO",
            "alcance":"Diagnosticos exploratorios de calibracion; no nueva validacion ni seleccion de modelo."}
if __name__=="__main__":print(json.dumps(replay(sys.argv[1]),indent=2,allow_nan=False))
