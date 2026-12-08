"""M06.5: deterministic, read-only research queries; no LLM or network."""
import hashlib
import json
import re
import unicodedata
from .informe_osl_math import generar
from .grafo_osl_math import construir_grafo

PROFILE="osl-math-assistant-v1"
MODES=("resumen","proposicion","buscar","relaciones","certificados","pendientes")
ALIASES={"P01":"F40-N68","P02":"F40-CD01","P03":"F40-CD05",
         "P04":"F05-EQUIVALENCIA","P05":"F40-CD01-SUBOPTIMO"}

def digest(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),
                        ensure_ascii=True,allow_nan=False).encode()).hexdigest()

def tokens(s):
    s=unicodedata.normalize("NFKD",s.casefold())
    s="".join(c for c in s if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]+",s))

def consultar(db,modo,consulta="",limite=10,paquete=None,expected_head=None):
    if modo not in MODES or type(consulta) is not str or len(consulta)>512:
        raise ValueError("invalid query")
    if type(limite) is not int or not 1<=limite<=50:
        raise ValueError("invalid limit")
    q=consulta.strip()
    needs_query=modo in ("proposicion","buscar","relaciones")
    if needs_query!=bool(q):
        raise ValueError("query required or not supported by mode")
    r=generar(db,paquete,expected_head)
    claims={}
    for p in r["proposiciones"]:
        claims[p["id"]]={"id":p["id"],"enunciado":p["enunciado"],
            "validez":p["validez"],"alcance":p["alcance"],"novedad":p["novedad"],
            "hipotesis":p["hipotesis"],"limites":p["limites"],
            "evidencia":p["evidencia"],"sha256_proposicion":p["sha256_proposicion"],
            "bibliografia":p["revision_bibliografica"],"certificado":p["certificado_formal"]}
    for p in r["derivadas"]:
        claims[p["id"]]={"id":p["id"],"enunciado":p["enunciado"],"validez":p["estado"],
            "novedad":p["novedad"],"evidencia_derivada":p,
            "limites":["No se establece optimalidad de la alternativa ni originalidad."]}
    key=ALIASES.get(q.upper(),q.upper())
    status="RESULTADO"
    total=0
    if modo=="resumen":
        data={"biblioteca":r["metricas"],"grafo":r["metricas_grafo"],
              "certificados":r["metricas_certificados"],"excluidas":r["excluidas"]}
    elif modo=="pendientes":
        data={"obligaciones":r["pendientes"],"limites":r["limites"],
              "bibliografia":r["bibliografia"]["limitaciones"]}
    elif modo=="certificados":
        data={"certificados":r["certificados"],"reportes_declarados":r["reportes_lean"]}
    elif modo=="proposicion":
        data=claims.get(key)
        if data is None: status="SIN_COINCIDENCIA"
    elif modo=="buscar":
        wanted=tokens(q)
        matches=[]
        for p in claims.values():
            fields=[p["id"],p["enunciado"],p["validez"],p.get("alcance","")]
            fields+=p.get("hipotesis",[])+p.get("limites",[])
            present=tokens(" ".join(fields))
            overlap=wanted & present
            if overlap:
                matches.append({"id":p["id"],"enunciado":p["enunciado"],
                    "validez":p["validez"],"terminos":sorted(overlap),
                    "puntuacion":len(overlap),"registro":p})
        matches.sort(key=lambda x:(-x["puntuacion"],x["id"]))
        total=len(matches)
        data=matches[:limite]
        if not data: status="SIN_COINCIDENCIA"
    else:
        g=construir_grafo(db,paquete,r["registry_head"])
        if g["sha256_grafo"]!=r["sha256_grafo"]:
            raise ValueError("graph/query snapshot mismatch")
        selected=[n for n in g["nodos"] if n["id"]==q or n["etiqueta"]==key]
        if not selected:
            status="SIN_COINCIDENCIA"; data=[]
        else:
            ids={n["id"] for n in selected}
            edges=[a for a in g["aristas"] if a["origen"] in ids or a["destino"] in ids]
            total=len(edges)
            edges=edges[:limite]
            others=ids|{a["origen"] for a in edges}|{a["destino"] for a in edges}
            data={"nodos":[n for n in g["nodos"] if n["id"] in others],
                  "aristas":edges}
    result={"profile":PROFILE,"modo":modo,"consulta":q,"estado":status,
            "registry_head":r["registry_head"],"sha256_informe":r["sha256_informe"],
            "resultado":data,"coincidencias_totales":total if modo in ("buscar","relaciones") else None,
            "limite":limite,"advertencia":"Recuperación determinista, no razonamiento generativo ni prueba nueva. Ausencia de coincidencia no demuestra inexistencia."}
    result["sha256_respuesta"]=digest(result)
    return result
