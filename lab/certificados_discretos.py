"""M03: certificados de exclusion por prefijos binarios disjuntos.
Modelo: N par, N/2 unos, correlaciones lineales con signo.
Limites deliberados del piloto; no certifica dimensiones grandes.
"""
from collections import Counter
from math import comb
from .descubrimientos import energia

MAX_N = 20
MAX_LEAVES = 1_100_000


def _params(n, h):
    if type(n) is not int or not 2 <= n <= MAX_N or n % 2:
        raise ValueError("dimension fuera del piloto")
    if type(h) is not int or not 0 <= h <= n // 2:
        raise ValueError("umbral invalido")


def _counts(p):
    return Counter(i-j for i,a in enumerate(p) if a == "1"
                   for j,b in enumerate(p) if b == "0")


def _balanced(n, p):
    free = n-len(p)
    need = n//2-p.count("1")
    return comb(free, need) if 0 <= need <= free else 0


def _prefix(p, n):
    if type(p) is not str or len(p)>n or any(c not in "01" for c in p):
        raise ValueError("prefijo invalido")


def generar_exclusion(n, h):
    """Generador de prueba de inexistencia de E<=h; falla si hay testigo."""
    _params(n,h)
    leaves = []
    stack = [""]
    while stack:
        p = stack.pop()
        if not _balanced(n,p):
            leaves.append({"p":p,"regla":"BALANCE"})
        else:
            ds = [d for d,c in _counts(p).items() if c>h]
            if ds:
                leaves.append({"p":p,"regla":"CORRELACION","d":min(ds)})
            elif len(p)==n:
                raise ValueError("existe configuracion factible")
            else:
                stack.extend((p+"1",p+"0"))
        if len(leaves)>MAX_LEAVES:
            raise ValueError("presupuesto de certificado")
    return {"version":1,"n":n,"h":h,"hojas":leaves}


def verificar_exclusion(cert):
    """Verifica cobertura disjunta por intervalos y cada poda por aritmetica."""
    if type(cert) is not dict or set(cert)!={"version","n","h","hojas"}:
        raise ValueError("esquema de certificado")
    if type(cert["version"]) is not int or cert["version"]!=1:
        raise ValueError("version")
    n,h=cert["n"],cert["h"]
    _params(n,h)
    leaves=cert["hojas"]
    if type(leaves) is not list or not 0<len(leaves)<=MAX_LEAVES:
        raise ValueError("numero de hojas")
    intervals=[]
    total=0
    rules=Counter()
    for leaf in leaves:
        if type(leaf) is not dict or "p" not in leaf or "regla" not in leaf:
            raise ValueError("hoja invalida")
        p,rule=leaf["p"],leaf["regla"]
        _prefix(p,n)
        b=_balanced(n,p)
        if rule=="BALANCE":
            if set(leaf)!={"p","regla"} or b!=0:
                raise ValueError("poda de balance falsa")
        elif rule=="CORRELACION":
            if set(leaf)!={"p","regla","d"} or type(leaf["d"]) is not int:
                raise ValueError("desplazamiento invalido")
            d=leaf["d"]
            if not 0<abs(d)<n:
                raise ValueError("desplazamiento fuera de dominio")
            # Implementacion independiente del generador: contar por desplazamiento.
            count=sum(p[j]=="0" and p[j+d]=="1"
                      for j in range(len(p)) if 0<=j+d<len(p))
            if count<=h:
                raise ValueError("poda de correlacion falsa")
        else:
            raise ValueError("regla desconocida")
        width=1<<(n-len(p))
        start=int(p or "0",2)*width
        intervals.append((start,start+width))
        total+=b
        rules[rule]+=1
    end=0
    for start,stop in sorted(intervals):
        if start!=end:
            raise ValueError("cobertura incompleta o solapada")
        end=stop
    if end!=1<<n or total!=comb(n,n//2):
        raise ValueError("cobertura incompleta")
    return {"estado":"EXCLUSION_VERIFICADA","n":n,"h":h,
            "cota_inferior":h+1,"balanceadas":total,"hojas":len(leaves),
            "reglas":dict(rules)}


def verificar_optimo(cert, mask):
    proof=verificar_exclusion(cert)
    e=energia(proof["n"],mask)
    if e!=proof["cota_inferior"]:
        raise ValueError("las cotas no coinciden")
    return {**proof,"estado":"OPTIMO_EXACTO","energia":e,
            "cota_superior":e,"novedad":"NO_EVALUADA"}
