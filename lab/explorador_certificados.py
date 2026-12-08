"""M06.3: read-only explorer; historical CI is not a fresh kernel replay."""
import hashlib
import json
from html import escape
from .panel_osl_math import construir
from .registro_matematico import auditar
from .adaptador_lean import ALLOWED_AXIOMS

PROFILE="osl-math-certificates-v1"

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),
                       ensure_ascii=True,allow_nan=False).encode()).hexdigest()

def explorar(db,paquete=None,expected_head=None):
    panel=construir(db,paquete,expected_head)
    state=auditar(db,panel["registry_head"])
    linked=[]
    for p in panel["proposiciones"]:
        c=p["certificado_formal"]
        if c is None: continue
        r=c["certificado"]
        targets=[{"nombre":name,"axiomas":axioms,
                  "politica":"COMPATIBLE" if set(axioms)<=ALLOWED_AXIOMS else "NO_COMPATIBLE"}
                 for name,axioms in sorted(r["targets"].items())]
        linked.append({"id":p["id"],"enunciado":p["enunciado"],
            "sha256_proposicion":c["sha256_proposicion"],"digest_evidencia":c["digest_evidencia"],
            "estado_formal":c["estado_formal"],"integridad":c["integridad"],
            "nanoda":c["nanoda"],"novedad":c["novedad"],"vinculo":c["vinculo"],
            "alcance":r["scope"],"limites":r["limitations"],
            "repositorio":r["repository"],"commit":r["commit"],
            "run_id":r["run_id"],"job_id":r["job_id"],"artifact_id":r["artifact_id"],
            "artifact_bytes":r["artifact_bytes"],"sha256_zip":r["artifact_sha256"],
            "sha256_fuente":r["source_sha256"],"sha256_original":r["original_sha256"],
            "blob_fuente":r["source_blob_sha1"],"lean_version":r["lean_version"],
            "lean_commit":r["lean_commit"],"teoremas":r["theorems"],"objetivos":targets,
            "archivos":[{"nombre":n,"sha256":h} for n,h in sorted(r["files"].items())]})
    latest={x["digest"] for x in state["latest"].values()}
    reports=[]
    for ev in state["events"]:
        if ev["kind"]!="LEAN": continue
        r=ev["result"]
        s=ev["evidence"]
        reports.append({"id":ev["id"],"version":ev["version"],"digest":ev["digest"],
            "vigente":ev["digest"] in latest,"checker":s["checker"],"source":s["source"],
            "resultado":r,"clasificacion":"REPORTE_DECLARADO_NO_CERTIFICADO"})
    result={"profile":PROFILE,"registry_head":state["head"],"sha256_panel":panel["sha256_panel"],
        "certificados":linked,"reportes_lean":reports,
        "metricas":{"certificados_vinculados":len(linked),
            "teoremas_en_certificados":sum(c["teoremas"] for c in linked),
            "objetivos_auditados":sum(len(c["objetivos"]) for c in linked),
            "reportes_declarados":len(reports),
            "paquetes_reverificados":sum(c["integridad"]["estado"]=="PASS_INTEGRIDAD" for c in linked),
            "replays_nuevos":0},
        "limite":"No ejecuta Lean ni Nanoda. No autentica productores ni certifica originalidad. Los reportes declarados no cuentan como certificados."}
    result["sha256_explorador"]=digest(result)
    return result

def html_certificados(data):
    def e(v): return escape(str(v),quote=True)
    def rows(items):
        return "<dl>"+"".join("<dt>"+e(k)+"</dt><dd>"+e(v)+"</dd>" for k,v in items)+"</dl>"
    out=['<!doctype html><html lang="es"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">',
         '<title>OSL-MATH | Certificados</title><style>',
         'body{font:16px/1.55 system-ui;background:#f6f8fa;color:#152536}main{max-width:1050px;margin:auto;padding:24px}article,details{background:white;border:1px solid #ccd5df;border-radius:10px;padding:16px;margin:14px 0}dd,code,td{overflow-wrap:anywhere}dt{font-weight:600}dd{margin:0 0 .7em}table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{text-align:left;padding:8px;border-bottom:1px solid #ccd5df}summary{cursor:pointer;font-weight:600}a{color:#14566b}</style></head><body><main>',
         '<h1>OSL-MATH · Explorador de certificados</h1><p><a href="index.html">Volver al panel</a></p>',
         '<p>'+e(data["limite"])+'</p>',rows(data["metricas"].items()),'<h2>Certificados vinculados</h2>']
    if not data["certificados"]: out.append("<p>No hay certificados vinculados.</p>")
    for c in data["certificados"]:
        out.extend(['<article><h3>'+e(c["id"])+'</h3><p>'+e(c["enunciado"])+'</p>',
          rows((("Estado formal",c["estado_formal"]),("Integridad",c["integridad"]["estado"]),
                ("Replay nuevo",c["integridad"]["replay_nuevo"]),("Nanoda",c["nanoda"]),
                ("Originalidad",c["novedad"]),("Alcance",c["alcance"]),("Vínculo",c["vinculo"]))),
          '<h4>Límites</h4><ul>'+"".join("<li>"+e(v)+"</li>" for v in c["limites"])+'</ul>',
          '<details open><summary>Objetivos y axiomas auditados</summary><table><thead><tr><th>Objetivo</th><th>Axiomas</th><th>Política</th></tr></thead><tbody>'])
        for t in c["objetivos"]:
            out.append("<tr><td>"+e(t["nombre"])+"</td><td>"+e(", ".join(t["axiomas"]))+"</td><td>"+e(t["politica"])+"</td></tr>")
        out.extend(['</tbody></table></details><details><summary>Procedencia y huellas</summary>',
            rows((("Repositorio",c["repositorio"]),("Commit",c["commit"]),("Run",c["run_id"]),
                  ("Job",c["job_id"]),("Artefacto",c["artifact_id"]),("Bytes",c["artifact_bytes"]),
                  ("Lean",c["lean_version"]),("Revisión Lean",c["lean_commit"]),
                  ("SHA-256 ZIP",c["sha256_zip"]),("SHA-256 código",c["sha256_fuente"]),
                  ("Blob Git",c["blob_fuente"]),("SHA-256 prueba original",c["sha256_original"]),
                  ("SHA-256 proposición",c["sha256_proposicion"]),("Digest evidencia",c["digest_evidencia"]))),
            '<h4>Inventario de archivos</h4>',rows((a["nombre"],a["sha256"]) for a in c["archivos"]),
            '</details></article>'])
    out.append("<h2>Reportes declarados sin certificación OSL</h2>")
    if not data["reportes_lean"]: out.append("<p>No hay reportes LEAN registrados.</p>")
    for r in data["reportes_lean"]:
        out.extend(['<article><h3>'+e(r["id"])+" v"+e(r["version"])+'</h3>',
            rows((("Clasificación",r["clasificacion"]),("Vigente",r["vigente"]),
                  ("Digest",r["digest"]),("Checker",r["checker"]["name"]),
                  ("Política declarada",r["resultado"]["politica_declarada"]),
                  ("Integridad",r["resultado"]["integridad_artefactos"]),
                  ("Demostración",r["resultado"]["demostracion_formal"]),
                  ("Replay",r["resultado"]["replay_independiente"]))),'</article>'])
    out.append('<footer>'+rows((("Head",data["registry_head"]),("SHA-256 explorador",data["sha256_explorador"])))+'</footer></main></body></html>')
    return "\n".join(out)+"\n"
