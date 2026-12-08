"""Verify the v1 frozen source profile. This is not a signature."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PATHS=frozenset({
    "lab/registro_matematico.py","herramientas/registro_osl_math.py",
    "lab/biblioteca_matematica.py","lab/descubrimientos.py",
    "lab/certificados_discretos.py","lab/certificados_historicos.py",
    "lab/adaptador_erdos.py","lab/adaptador_packing.py","lab/adaptador_ntt.py",
    "lab/adaptador_q.py","lab/adaptador_lean.py","lab/importadores_matematicos.py"
})


def verificar(root=ROOT):
    root=Path(root)
    manifest=json.loads((root/"docs/OSL_MATH_V1_MANIFEST.json").read_text(encoding="utf-8"))
    if manifest["schema"]!=1 or manifest["profile"]!="osl-math-v1" or manifest["event_schema"]!=1:
        raise ValueError("unsupported manifest")
    rows=manifest["files"]
    if len(rows)!=len(PATHS) or {r["path"] for r in rows}!=PATHS:
        raise ValueError("incomplete or unexpected file inventory")
    mismatches=[]
    for row in rows:
        raw=(root/row["path"]).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=row["sha256"]:
            mismatches.append(row["path"])
    return {"profile":manifest["profile"],"source_commit":manifest["source_commit"],
            "files":len(rows),"mismatches":mismatches,
            "status":"PASS" if not mismatches else "FAIL"}


if __name__=="__main__":
    result=verificar()
    print(json.dumps(result,indent=2,sort_keys=True))
    raise SystemExit(0 if result["status"]=="PASS" else 1)
