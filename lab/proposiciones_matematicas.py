"""M05.1: read-only scientific projection of the frozen v1 registry.

Canonical claim templates bind to the exact M02 evidence, not arbitrary text.
A separate projection preserves v1 and never upgrades novelty or formal status.
"""
from . import biblioteca_matematica as m02
from .registro_matematico import auditar
import hashlib
import json

PROFILE="osl-math-propositions-v1"
TEMPLATES={
    "F40-N68":{
        "tipo":"COTA_SUPERIOR",
        "enunciado":"Existe x en B_68 tal que E(x) <= 14.",
        "cuantificadores":["EXISTE x en B_68"],
        "hipotesis":["B_N: cadenas binarias de longitud N con N/2 unos",
                     "E(x): maximo de correlaciones lineales cruzadas con signo"],
        "alcance":"EXISTENCIAL_N68",
        "limites":["No demuestra que E=14 sea el minimo global.",
                   "No excluye la existencia de una configuracion con E<=13."]},
    "F40-CD01":{
        "tipo":"MINIMO_LOCAL_ESTRICTO",
        "enunciado":"Existe x en B_28 con E(x)=7 y E(y)>7 para todo vecino y de x.",
        "cuantificadores":["EXISTE x en B_28","PARA TODO y vecino de x"],
        "hipotesis":["B_N balanceado","E por correlaciones lineales con signo",
                     "Vecindad: intercambio de exactamente un uno y un cero"],
        "alcance":"EXISTENCIAL_N28",
        "limites":["No demuestra minimo global ni que el minimo local sea suboptimo."]},
    "F40-CD05":{
        "tipo":"DISTANCIA_RESTRINGIDA",
        "enunciado":"Para el par A=93190760, B=1032127087 en B_30, la distancia libre es 6 y la distancia en el subgrafo E<=8 es 7.",
        "cuantificadores":["PAR FIJO A,B en B_30"],
        "hipotesis":["B_N balanceado","E por correlaciones lineales con signo",
                     "Aristas por intercambio de uno y cero","Capacidad h=8"],
        "alcance":"PAR_FIJO_N30",
        "limites":["No generaliza a todos los pares ni a otros umbrales."]},
    "F05-EQUIVALENCIA":{
        "tipo":"PROPOSICION_GENERAL",
        "enunciado":"En un grafo finito conexo no vacio con energia entera, son equivalentes: (i) H(a,b)<=e*+1 para todos los optimos a,b y min_{a optimo} H(x,a)<=E(x)+1 para todo x; (ii) H(x,y)<=max(E(x),E(y))+1 para todo x,y; (iii) para cada entero h>=e*, todos los vertices de G_h pertenecen a una misma componente de G_{h+1}.",
        "cuantificadores":["PARA TODO grafo finito conexo no vacio","PARA TODA energia entera"],
        "hipotesis":["e*=min E","G_h inducido por vertices E<=h",
                     "H(x,y): minimo sobre caminos del maximo de energia de sus vertices"],
        "alcance":"GENERAL_CONDICIONAL",
        "limites":["La equivalencia no demuestra que las tres condiciones se cumplan para todo grafo.",
                   "Demostracion escrita referenciada; revision independiente y Lean pendientes."]}
}


def _digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),
                                     ensure_ascii=True,allow_nan=False).encode()).hexdigest()


def catalogar(db,expected_head=None):
    """Audit registry then project only exact canonical M02 events.

    Other contract results remain visible in the registry but are not promoted
    to propositions by this module. Latest versions with mismatching sources
    are excluded explicitly. No caller-supplied scientific status is accepted.
    """
    state=auditar(db,expected_head)
    canonical={r["id"]:r for r in m02.registros()}
    claims=[];excluded=[]
    for id,template in TEMPLATES.items():
        event=state["latest"].get(id)
        expected=canonical[id]
        if event is None:
            excluded.append({"id":id,"motivo":"EVIDENCIA_AUSENTE"})
            continue
        if (event["kind"]!="M02" or event["evidence"]!=expected
                or event["source"]!={"reference":expected["fuente"],"sha256":expected["sha256_fuente"]}):
            excluded.append({"id":id,"motivo":"VINCULO_NO_CANONICO"})
            continue
        r=event["result"]
        validity=r["validez"]
        level=("VERIFICADO_COMPUTACIONAL" if validity=="VERIFICADO_COMPUTACIONAL"
               else "FALLIDO" if validity=="FALLIDO" else "PENDIENTE_REVISION")
        claim={"id":id,**json.loads(json.dumps(template)),
               "validez":level,"novedad":"NO_EVALUADA",
               "formalizacion":"NO_VERIFICADA_POR_OSL",
               "evidencia":{"id":event["id"],"version":event["version"],
                            "digest":event["digest"],"sha256_fuente":expected["sha256_fuente"],
                            "referencia":expected["fuente"],
                            "autenticidad_fuente":"NO_VERIFICADA"},
               "bibliografia":[]}
        claim["sha256_proposicion"]=_digest(claim)
        claims.append(claim)
    return {"profile":PROFILE,"registry_head":state["head"],
            "proposiciones":claims,"excluidas":excluded,
            "otros_registros":sorted(set(state["latest"])-set(TEMPLATES)),
            "originalidad_confirmada":0,"pruebas_formales_osl":0}
