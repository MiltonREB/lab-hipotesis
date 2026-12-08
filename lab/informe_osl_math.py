"""M06.4: deterministic scientific reports from audited projections."""
import hashlib
import json
from html import escape
from .panel_osl_math import construir
from .grafo_osl_math import construir_grafo
from .explorador_certificados import explorar

PROFILE="osl-math-report-v1"

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),
                      ensure_ascii=True,allow_nan=False).encode()).hexdigest()

def generar(db,paquete=None,expected_head=None):
    panel=construir(db,paquete,expected_head)
    head=panel["registry_head"]
    graph=construir_grafo(db,paquete,head)
    certs=explorar(db,paquete,head)
    if any(x["sha256_panel"]!=panel["sha256_panel"] for x in (graph,certs)):
        raise ValueError("report snapshot mismatch")
    report={"profile":PROFILE,"registry_head":head,"sha256_panel":panel["sha256_panel"],
            "sha256_grafo":graph["sha256_grafo"],"sha256_explorador":certs["sha256_explorador"],
            "metricas":panel["metricas"],"metricas_grafo":graph["metricas"],
            "metricas_certificados":certs["metricas"],
            "proposiciones":panel["proposiciones"],"derivadas":panel["derivadas"],
            "certificados":certs["certificados"],"reportes_lean":certs["reportes_lean"],
            "bibliografia":panel["bibliografia"],"excluidas":panel["excluidas"],
            "otros_registros":panel["otros_registros"],"pendientes":panel["pendientes"],
            "limites":[graph["limite"],certs["limite"],
                "Informe descriptivo; no equivale a revisión por pares ni a un artículo publicado.",
                "No se mide rendimiento de motores ni se infiere prioridad científica."],
            "privacidad":panel["privacidad"]}
    report["sha256_informe"]=digest(report)
    return report

def texto_informe(r):
    """Plain text source, suitable for archival and safe HTML rendering."""
    lines=["OSL-MATH | Informe científico reproducible",
           "Perfil: "+r["profile"],"",
           "1. Resumen cuantitativo"]
    for label,m in (("Biblioteca",r["metricas"]),("Grafo",r["metricas_grafo"]),
                    ("Certificados",r["metricas_certificados"])):
        lines.append(label+":")
        for k,v in sorted(m.items()):
            lines.append("  "+k+": "+json.dumps(v,ensure_ascii=False,sort_keys=True))
    lines.extend(["","2. Método y trazabilidad",
        "Auditoría del registro, proyecciones vinculadas al mismo head y verificación de identidad.",
        "Los estados históricos se conservan; ninguna declaración externa se promueve automáticamente.",
        "Head: "+r["registry_head"],"SHA-256 panel: "+r["sha256_panel"],
        "SHA-256 grafo: "+r["sha256_grafo"],"SHA-256 explorador: "+r["sha256_explorador"],
        "","3. Proposiciones canónicas"])
    for p in r["proposiciones"]:
        lines.extend(["",p["id"]+" — "+p["enunciado"],
           "Validez base: "+p["validez"],"Alcance: "+p["alcance"],
           "Originalidad: "+p["novedad"],
           "Hipótesis: "+ "; ".join(p["hipotesis"]),
           "Límites históricos: "+ "; ".join(p["limites"]),
           "Evidencia: "+p["evidencia"]["referencia"],
           "Digest evento: "+p["evidencia"]["digest"],
           "SHA-256 proposición: "+p["sha256_proposicion"]])
        rev=p["revision_bibliografica"]
        if rev:
            lines.extend(["Contraste bibliográfico: "+rev["relacion"],rev["nota"]])
            for s in rev["fuentes"]:
                lines.append("  "+s["title"]+" | "+s["url"]+" | "+s["locator"])
        c=p["certificado_formal"]
        if c:
            lines.append("Certificación posterior vinculada: "+c["estado_formal"])
    lines.extend(["","4. Proposiciones derivadas"])
    for p in r["derivadas"]:
        lines.extend([p["id"]+" — "+p["enunciado"],"Estado: "+p["estado"],
            "Energía local: "+str(p["energia_local"])+"; alternativa: "+str(p["energia_alternativa"]),
            "Testigo alternativo: "+p["atribucion_alternativa"]+" | "+p["fuente_alternativa"],
            "Digest evidencia local: "+p["digest_evidencia_local"],
            "Originalidad: "+p["novedad"]])
    lines.extend(["","5. Certificación formal"])
    for c in r["certificados"]:
        lines.extend([c["id"]+" — "+c["estado_formal"],
            "Alcance: "+c["alcance"],"Vínculo: "+c["vinculo"],
            "Integridad: "+c["integridad"]["estado"],
            "Replay nuevo: "+c["integridad"]["replay_nuevo"]+"; Nanoda: "+c["nanoda"],
            "Lean "+c["lean_version"]+" | commit "+c["commit"],
            "Run "+str(c["run_id"])+" | artefacto "+str(c["artifact_id"]),
            "SHA-256 ZIP: "+c["sha256_zip"],"Teoremas: "+str(c["teoremas"]),
            "Objetivos auditados:"])
        for t in c["objetivos"]:
            lines.append("  "+t["nombre"]+": "+", ".join(t["axiomas"])+" | "+t["politica"])
        lines.extend("  Límite: "+x for x in c["limites"])
    lines.extend(["","6. Reportes declarados (no certificados)"])
    for v in r["reportes_lean"]:
        lines.append(v["id"]+" v"+str(v["version"])+" | "+v["clasificacion"]+
                     " | "+v["resultado"]["politica_declarada"])
    lines.extend(["","7. Exclusiones y registros sin proposición canónica"])
    lines.extend(x["id"]+" | "+x["motivo"] for x in r["excluidas"])
    lines.extend(r["otros_registros"])
    lines.extend(["","8. Límites y obligaciones pendientes"])
    lines.extend(r["bibliografia"]["limitaciones"]+r["limites"]+r["pendientes"])
    lines.extend(["","9. Huella y privacidad","SHA-256 informe JSON: "+r["sha256_informe"],
                  r["privacidad"]])
    return "\n".join(lines)+"\n"

def html_informe(r):
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">'
        '<title>OSL-MATH | Informe científico</title><style>'
        'body{font:16px/1.55 system-ui;color:#152536;background:#f6f8fa}main{max-width:960px;margin:auto;padding:24px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;background:white;padding:24px;border:1px solid #ccd5df;border-radius:10px}a{color:#14566b}@media print{body{background:white}main{padding:0}pre{border:0;padding:0}nav{display:none}}</style>'
        '</head><body><main><nav><a href="index.html">Volver al panel</a></nav>'
        '<pre>'+escape(texto_informe(r),quote=True)+'</pre></main></body></html>\n')
