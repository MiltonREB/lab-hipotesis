"""M06.2: typed provenance graph; not a logical dependency oracle."""
import hashlib
import json
from collections import Counter
from html import escape
from .panel_osl_math import construir
from .registro_matematico import auditar

PROFILE="osl-math-graph-v1"
MAX_NODES=10000
MAX_EDGES=100000

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),
                       ensure_ascii=True,allow_nan=False).encode()).hexdigest()

def construir_grafo(db,paquete=None,expected_head=None):
    panel=construir(db,paquete,expected_head)
    state=auditar(db,panel["registry_head"])
    nodes={}
    edges=[]
    seen=set()
    def node(key,kind,label,**fields):
        value={"id":key,"tipo":kind,"etiqueta":label,**fields}
        if key in nodes and nodes[key]!=value:
            raise ValueError("node identity collision")
        nodes[key]=value
        if len(nodes)>MAX_NODES: raise ValueError("node budget exceeded")
        return key
    def edge(a,b,relation,qualification):
        if a not in nodes or b not in nodes: raise ValueError("missing graph endpoint")
        key=(a,b,relation,qualification)
        if key not in seen:
            seen.add(key)
            edges.append(dict(origen=a,destino=b,relacion=relation,calificacion=qualification))
        if len(edges)>MAX_EDGES: raise ValueError("edge budget exceeded")
    latest={e["digest"] for e in state["latest"].values()}
    for ev in state["events"]:
        node("ev:"+ev["digest"],"EVIDENCIA_VERSION",ev["id"]+" v"+str(ev["version"]),
             secuencia=ev["seq"],contrato=ev["kind"],vigente=ev["digest"] in latest)
    for ev in state["events"]:
        a="ev:"+ev["digest"]
        if ev["supersedes"]:
            edge(a,"ev:"+ev["supersedes"],"SUSTITUYE","HISTORIAL_AUDITADO")
        for link in ev["links"]:
            edge(a,"ev:"+link["digest"],link["relation"],"DECLARADA_NO_DEMOSTRADA")
    for p in panel["proposiciones"]:
        a=node("prop:"+p["sha256_proposicion"],"PROPOSICION",p["id"],alcance=p["alcance"])
        edge(a,"ev:"+p["evidencia"]["digest"],"RESPALDADA_POR","VINCULO_CANONICO_AUDITADO")
        r=p["revision_bibliografica"]
        if r:
            for source in r["fuentes"]:
                b=node("ref:"+digest(source),"REFERENCIA",source["title"],url=source["url"])
                edge(a,b,"CONTRASTE_BIBLIOGRAFICO","REVISION_PRELIMINAR")
        f=p["certificado_formal"]
        if f:
            z=f["certificado"]
            b=node("cert:"+z["artifact_sha256"],"CERTIFICADO_LEAN",
                   "Lean run "+str(z["run_id"]),estado=f["estado_formal"],
                   integridad=f["integridad"]["estado"],nanoda=f["nanoda"])
            edge(a,b,"CERTIFICADO_VINCULADO","REVISION_SEMANTICA_DOCUMENTADA")
            for t,axioms in sorted(z["targets"].items()):
                k=node("thm:"+z["source_sha256"]+":"+t,"OBJETIVO_FORMAL",t,axiomas=axioms)
                edge(b,k,"AUDITA_OBJETIVO","LEAN_CI_PASS")
    for p in panel["derivadas"]:
        a=node("der:"+digest(p),"PROPOSICION_DERIVADA",p["id"],estado=p["estado"])
        edge(a,"ev:"+p["digest_evidencia_local"],"USA_TESTIGO_LOCAL","CONTRASTE_RECALCULADO")
        b=node("ext:"+digest({"url":p["fuente_alternativa"],"mask":p["mask_alternativa"]}),
               "TESTIGO_EXTERNO","Testigo alternativo N28",url=p["fuente_alternativa"],
               energia=p["energia_alternativa"],atribucion=p["atribucion_alternativa"])
        edge(a,b,"USA_TESTIGO_EXTERNO","CONTRASTE_RECALCULADO")
    graph={"profile":PROFILE,"registry_head":state["head"],"sha256_panel":panel["sha256_panel"],
           "nodos":sorted(nodes.values(),key=lambda n:n["id"]),
           "aristas":sorted(edges,key=lambda e:(e["origen"],e["destino"],e["relacion"],e["calificacion"])),
           "metricas":{"nodos":len(nodes),"aristas":len(edges),
                       "por_tipo":dict(sorted(Counter(n["tipo"] for n in nodes.values()).items())),
                       "relaciones_declaradas":sum(e["calificacion"]=="DECLARADA_NO_DEMOSTRADA" for e in edges),
                       "dependencias_logicas_demostradas":0},
           "limite":"No se extraen dependencias lógicas de Lean; vínculos bibliográficos y semánticos no son pruebas."}
    graph["sha256_grafo"]=digest(graph)
    return graph

def html_grafo(graph):
    """Accessible static adjacency view, escaped text, no remote resources."""
    def e(v): return escape(str(v),quote=True)
    nodes={n["id"]:n for n in graph["nodos"]}
    ids={k:"n"+str(i) for i,k in enumerate(nodes)}
    outgoing={k:[] for k in nodes}
    for a in graph["aristas"]: outgoing[a["origen"]].append(a)
    out=['<!doctype html><html lang="es"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">',
         '<title>OSL-MATH | Relaciones científicas</title><style>',
         'body{font:16px/1.5 system-ui;color:#152536;background:#f6f8fa}main{max-width:1000px;margin:auto;padding:20px}article{background:white;border:1px solid #ccd5df;border-radius:10px;padding:14px;margin:12px 0}a{color:#14566b}code{overflow-wrap:anywhere}small{color:#526273}li{margin:.3em 0}</style></head><body><main>',
         '<h1>OSL-MATH · Grafo de relaciones</h1><p>'+e(graph["limite"])+'</p>',
         '<p>Nodos: '+e(graph["metricas"]["nodos"])+' · Aristas: '+e(graph["metricas"]["aristas"])+'</p>',
         '<p><a href="index.html">Volver al panel</a></p><h2>Índice de nodos</h2><ul>']
    for k,n in nodes.items():
        out.append('<li><a href="#'+ids[k]+'">'+e(n["etiqueta"])+'</a> · '+e(n["tipo"])+'</li>')
    out.append('</ul><h2>Relaciones salientes</h2>')
    for k,n in nodes.items():
        out.append('<article id="'+ids[k]+'"><h3>'+e(n["etiqueta"])+'</h3><small>'+e(n["tipo"])+' · '+e(k)+'</small><ul>')
        for a in outgoing[k]:
            b=a["destino"]
            out.append('<li>'+e(a["relacion"])+' → <a href="#'+ids[b]+'">'+e(nodes[b]["etiqueta"])+'</a> <small>['+e(a["calificacion"])+']</small></li>')
        if not outgoing[k]: out.append('<li>Sin relaciones salientes</li>')
        out.append('</ul></article>')
    out.append('<footer><p>Head: <code>'+e(graph["registry_head"])+'</code></p><p>SHA-256: <code>'+e(graph["sha256_grafo"])+'</code></p></footer></main></body></html>')
    return "\n".join(out)+"\n"
