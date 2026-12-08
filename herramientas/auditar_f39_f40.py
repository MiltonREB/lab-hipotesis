"""Uso: python -m herramientas.auditar_f39_f40 39|40 ruta.zip."""
import argparse
import hashlib
import io
import json
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile
from lab.certificados_historicos import verificar_raiz

HASHES = {
    39: "801c53f7951b3756d9a6d8f020ad3a0eeb2101b780a0b20a94a09bb02ca13ee0",
    40: "a0715747b5dc7318d47364fd8dd7205504da1076187c0f4d6836b783e6747978",
}


def auditar(fase, archivo):
    with Path(archivo).open("rb") as stream:
        raw = stream.read(32*1024*1024+1)
    if len(raw)>32*1024*1024 or hashlib.sha256(raw).hexdigest()!=HASHES[fase]:
        raise ValueError("ZIP de origen no autorizado")
    root=f"fase{fase}/"
    distinct={}; regions={}; count=0; margins=[]
    with ZipFile(io.BytesIO(raw)) as archive:
        for name in archive.namelist():
            if not name.startswith(root+"checkpoints/") or not name.endswith(".json"):
                continue
            record=json.loads(archive.read(name))
            c=record["case"];n,h,x,z=c["n"],c["h"],int(c["x"]),int(c["z"])
            regions[(n,h,x,z)]=None
            for p in record["policies"].values():
                cert=p.get("cert")
                if not cert: continue
                proof=verificar_raiz(n,h,x,z,cert)
                if proof["balanceadas"]!=int(p["coverage"]) or p["hits"]:
                    raise ValueError("contabilidad inconsistente")
                count+=1;margins.append(proof["margen"])
                distinct[(n,h,x,z,json.dumps(cert,sort_keys=True))]=proof
    result={"fase":fase,"sha256_fuente":HASHES[fase],"certificados":count,
            "distintos":len(distinct),"margen_minimo":min(margins),
            "margen_maximo":max(margins),"alcance":"REGIONAL",
            "optimalidad_global":"NO_EVALUADA"}
    if fase==40:
        covered={(n,x,z):p["balanceadas"] for (n,h,x,z,_),p in distinct.items() if h==13}
        if not all(x&zz or xx&z for (_,x,z),(_,xx,zz) in combinations(covered,2)):
            raise ValueError("regiones solapadas")
        from math import comb
        total=sum(comb(n-(x|z).bit_count(),n//2-x.bit_count()) for n,h,x,z in regions if h==13)
        result.update(regiones_certificadas_h13=len(covered),
                      balanceadas_certificadas_h13=sum(covered.values()),
                      balanceadas_regionales_h13=total)
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fase",type=int,choices=[39,40])
    parser.add_argument("archivo")
    args=parser.parse_args()
    print(json.dumps(auditar(args.fase,args.archivo),indent=2,sort_keys=True))
