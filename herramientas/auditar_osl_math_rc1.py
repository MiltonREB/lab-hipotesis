"""RC1 acceptance: byte inventory, frozen profile, deterministic local exports."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from .verificar_osl_math_v1 import verificar as verificar_v1

ROOT=Path(__file__).resolve().parents[1]
MANIFEST="docs/OSL_MATH_RC1_MANIFEST.json"
MANIFEST_BLOB="549cb55c6363abcde88ca0ccbf9275f9c99a351c"
BASE="2560fd78ba7c6d3abab2b33b66a6b6d376dbcb9b"
EXTRAS={MANIFEST,"herramientas/auditar_osl_math_rc1.py",
        "pruebas/test_osl_math_rc1.py",".github/workflows/osl-math-rc1.yml",
        "docs/OSL_MATH_M066.md"}
FILES={"index.html","panel.json","grafo.html","grafo.json","certificados.html",
       "certificados.json","informe.html","informe.txt","informe.json"}
QUERIES=(("resumen",),("proposicion","P04"),("buscar","mínimo local"),
         ("relaciones","P04"),("certificados",),("pendientes",))

def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def verificar_arbol(root=ROOT,check_tracked=True):
    root=Path(root)
    raw=(root/MANIFEST).read_bytes()
    if blob(raw)!=MANIFEST_BLOB: raise ValueError("manifest identity mismatch")
    m=json.loads(raw)
    if m["schema"]!=1 or m["profile"]!="osl-math-rc1" or m["source_commit"]!=BASE:
        raise ValueError("invalid RC1 manifest")
    rows=m["files"]
    paths={r["path"] for r in rows}
    if len(rows)!=153 or len(paths)!=153 or paths&EXTRAS or set(m["allowed_additions"])!=EXTRAS:
        raise ValueError("invalid RC1 inventory")
    if check_tracked:
        actual=set(subprocess.check_output(["git","ls-files","-z"],cwd=root).decode().rstrip("\0").split("\0"))
        if actual!=paths|EXTRAS: raise ValueError("tracked inventory mismatch")
    hashes={}
    for r in rows:
        p=root/r["path"]
        if p.is_symlink() or not p.is_file(): raise ValueError("missing regular file: "+r["path"])
        b=p.read_bytes()
        if len(b)!=r["bytes"] or blob(b)!=r["git_blob_sha1"]:
            raise ValueError("candidate source mismatch: "+r["path"])
        hashes[r["path"]]=hashlib.sha256(b).hexdigest()
    for p in sorted(EXTRAS):
        if not (root/p).is_file() or (root/p).is_symlink():
            raise ValueError("missing acceptance file: "+p)
        hashes[p]=hashlib.sha256((root/p).read_bytes()).hexdigest()
    v1=verificar_v1(root)
    if v1["status"]!="PASS": raise ValueError("frozen v1 mismatch")
    return {"estado":"PASS","baseline":BASE,"archivos_base":len(rows),
            "archivos_auditoria":len(EXTRAS),"perfil_v1":v1,"sha256":hashes}

def _run(args,seed):
    env={**os.environ,"PYTHONHASHSEED":str(seed),"PYTHONUTF8":"1"}
    p=subprocess.run([sys.executable,"-m",*args],cwd=ROOT,env=env,
                     capture_output=True,timeout=120)
    if p.returncode: raise RuntimeError(p.stderr.decode("utf-8",errors="replace"))
    return p.stdout

def reproducir(paquete=None):
    paquete=str(Path(paquete).resolve()) if paquete is not None else None
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        outputs=[]
        for name,seed in (("first",0),("second",127)):
            work=root/name
            work.mkdir()
            db=work/"registro.sqlite"
            dest=work/"panel"
            _run(["herramientas.registro_osl_math","--db",str(db),"iniciar"],seed)
            before=db.read_bytes()
            cert=["--certificado",paquete] if paquete else []
            _run(["herramientas.panel_osl_math","--db",str(db),"--output",str(dest),
                  "--grafo","--certificados","--informe",*cert],seed)
            if {p.name for p in dest.iterdir()}!=FILES: raise ValueError("export inventory mismatch")
            data={p.name:p.read_bytes() for p in dest.iterdir()}
            panel=json.loads(data["panel.json"])
            graph=json.loads(data["grafo.json"])
            explorer=json.loads(data["certificados.json"])
            report=json.loads(data["informe.json"])
            head=panel["registry_head"]
            if any(x["registry_head"]!=head for x in (graph,explorer,report)):
                raise ValueError("export head mismatch")
            if any(x["sha256_panel"]!=panel["sha256_panel"] for x in (graph,explorer,report)):
                raise ValueError("panel identity mismatch")
            if report["sha256_grafo"]!=graph["sha256_grafo"] or report["sha256_explorador"]!=explorer["sha256_explorador"]:
                raise ValueError("report identity mismatch")
            if panel["metricas"]["proposiciones"]!=5 or explorer["metricas"]["objetivos_auditados"]!=7:
                raise ValueError("unexpected scientific inventory")
            if explorer["metricas"]["paquetes_reverificados"]!=(1 if paquete else 0):
                raise ValueError("artifact verification mismatch")
            for i,q in enumerate(QUERIES):
                response=_run(["herramientas.asistente_osl_math","--db",str(db),
                       "--head",head,*cert,*q],seed)
                v=json.loads(response)
                if v["estado"]!="RESULTADO" or v["registry_head"]!=head or v["sha256_informe"]!=report["sha256_informe"]:
                    raise ValueError("query snapshot mismatch")
                data["consulta-"+str(i)+".json"]=response
            if before!=db.read_bytes(): raise ValueError("read-only contract violated")
            outputs.append(data)
        if outputs[0]!=outputs[1]: raise ValueError("exports not byte-identical")
        return {"estado":"PASS","exportaciones":9,"consultas":6,"comparaciones":15,
                "semillas_hash":[0,127],"head":head,
                "paquete":"PASS_INTEGRIDAD" if paquete else "NO_SUMINISTRADO",
                "replay_nuevo":"NO_EJECUTADO",
                "sha256":{k:hashlib.sha256(v).hexdigest() for k,v in sorted(outputs[0].items())}}

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--certificado")
    a=p.parse_args()
    result={"arbol":verificar_arbol(),"reproduccion":reproducir(a.certificado)}
    print(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False))

if __name__=="__main__": main()
