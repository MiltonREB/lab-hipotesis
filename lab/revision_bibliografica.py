"""Preliminary bibliography overlay on canonical scientific claims."""
import hashlib
import json
from pathlib import Path
from .proposiciones_matematicas import catalogar, TEMPLATES
from .descubrimientos import energia, perfil_local

ROOT=Path(__file__).resolve().parents[1]
SOURCE="https://botnet.com/topics/5abf2b4e-8021-40d2-b875-0bc879ba78ee"
A14=(1,2,3,4,5,6,10,16,23,24,25,26,27,28)


def comprobar_complemento():
    # Explicit published witness, checked independently; forum optimality ignored.
    mask=sum(1<<(i-1) for i in A14)
    alternative=energia(28,mask)
    local=perfil_local(28,155666684)
    if alternative!=6 or local["energia"]!=7 or not local["minimo_local_estricto"]:
        raise ValueError("witness verification failed")
    return {"id":"F40-CD01-SUBOPTIMO","estado":"VERIFICADO_COMPUTACIONAL",
            "enunciado":"Existe un minimo local estricto no global en B_28.",
            "energia_local":7,"energia_alternativa":6,
            "mask_local":155666684,"mask_alternativa":mask,
            "fuente_alternativa":SOURCE,"atribucion_alternativa":"EXTERNA",
            "optimalidad_alternativa":"NO_EVALUADA","novedad":"NO_EVALUADA"}


def revisar(db,expected_head=None):
    catalog=catalogar(db,expected_head)
    raw=(ROOT/"datos/bibliografia/m052_revision.json").read_bytes()
    review=json.loads(raw)
    if review["version"]!=1 or set(review["reviews"])!=set(TEMPLATES):
        raise ValueError("invalid review inventory")
    result=[]
    for p in catalog["proposiciones"]:
        r=review["reviews"][p["id"]]
        result.append({"id":p["id"],"sha256_proposicion":p["sha256_proposicion"],
                       "digest_evidencia":p["evidencia"]["digest"],
                       "validez":p["validez"],"novedad":"NO_EVALUADA",
                       "relacion":r["relation"],"nota":r["note"],
                       "fuentes":[review["sources"][s] for s in r["sources"]]})
    derived=[]
    for p in catalog["proposiciones"]:
        if p["id"]=="F40-CD01" and p["validez"]=="VERIFICADO_COMPUTACIONAL":
            derived.append({**comprobar_complemento(),
                            "digest_evidencia_local":p["evidencia"]["digest"]})
    return {"version":1,"registry_head":catalog["registry_head"],
            "sha256_revision":hashlib.sha256(raw).hexdigest(),
            "scope":review["scope"],"fecha":review["fecha"],
            "consultas":review["queries"],"limitaciones":review["limitations"],
            "revisiones":result,"proposiciones_derivadas":derived,
            "originalidad_confirmada":0}
