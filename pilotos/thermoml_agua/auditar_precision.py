"""Replay descriptive uncertainty diagnostics from the immutable ThermoML artifact."""
import argparse
import csv
import hashlib
import io
import json
import math
import zipfile
from pathlib import Path

EXPECTED="0b35267f3e0c4cc1b317eb58a602b0000f528ce0f0dde377f8adc00c729d39a8"
def rms(values):
    return math.sqrt(math.fsum(x*x for x in values)/len(values))

def auditar(path):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED:
        raise ValueError("unexpected archive hash")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.testzip() is not None: raise ValueError("bad CRC")
        names=z.namelist()
        if len(set(names))!=len(names): raise ValueError("duplicate archive members")
        manifest={}
        for line in z.read("SHA256SUMS").decode().splitlines():
            sha,name=line.split("  ",1)
            if name in manifest: raise ValueError("duplicate manifest entry")
            manifest[name]=sha
        actual={n for n in names if not n.endswith("/") and n!="SHA256SUMS"}
        if set(manifest)!=actual: raise ValueError("manifest coverage mismatch")
        for n,h in manifest.items():
            if hashlib.sha256(z.read(n)).hexdigest()!=h: raise ValueError("hash mismatch "+n)
        summary=json.loads(z.read("resumen_piloto.json"))
        entries=json.loads(z.read("datos/manifiesto.json"))["datasets"]
        result={}
        for d in entries:
            name=d["id"]; rows=list(csv.DictReader(io.StringIO(z.read("datos/"+d["ruta"]).decode())))
            if name=="benedetto": rows=[rows[i] for i in d["reservado"]]
            p=summary["parametros_calibrados"]["agua_cuadratico"]
            err=[];u=[];U=[]
            for row in rows:
                t=(float(row["T_K"])-310.)/25.
                q=(float(row["P_MPa"])-45.)/45.
                pred=math.fsum(v*t**int(k[1])*q**int(k[2]) for k,v in p.items())
                y=float(row["c_ms"]); sigma=float(row["u_c_ms"]); expanded=float(row["U95_ms"])
                if not all(map(math.isfinite,[pred,y,sigma,expanded])) or sigma<=0 or expanded<=0:
                    raise ValueError("invalid row")
                if not math.isclose(sigma,expanded/1.96,rel_tol=1e-12): raise ValueError("uncertainty conversion mismatch")
                err.append(pred-y);u.append(sigma);U.append(expanded)
            rmse=rms(err); normalized=rms([e/s for e,s in zip(err,u)])
            reported=summary["metricas_externas_y_reservado"][name]["agua_cuadratico"]
            if not math.isclose(rmse,reported["rmse"],rel_tol=1e-10) or not math.isclose(normalized,reported["rms_normalizado"],rel_tol=1e-10):
                raise ValueError("reported metrics mismatch")
            result[name]={"n":len(err),"rmse_ms":rmse,"u_rms_ms":rms(u),
                "rms_residuo_normalizado":normalized,"sesgo_ms":math.fsum(err)/len(err),
                "dentro_U95":sum(abs(e)<=s for e,s in zip(err,U)),
                "fuera_U95":sum(abs(e)>s for e,s in zip(err,U))}
    return {"estado":"PASS_REPRODUCCION_DESCRIPTIVA","sha256_zip":EXPECTED,
            "hashes_internos":len(manifest),"veredicto_original":summary["veredicto"]["estado"],
            "diagnostico":result,"advertencia":"No es una prueba inferencial de cobertura ni un presupuesto de incertidumbre de prediccion completo. Independencia metrologica no certificada; no se reevalua el veredicto."}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("zip",type=Path);args=p.parse_args()
    print(json.dumps(auditar(args.zip),indent=2,ensure_ascii=False,allow_nan=False))
