"""M04.5: independent audit of PRL-06 binary correlation artifacts.

The SDK accepts 2..2**22 bytes; this reference auditor deliberately supports
full exact verification only through 4096. No native engine is loaded.
"""
import hashlib
import struct
from pathlib import Path

MODEL = "prdu-balanced-linear-correlation-u32le-v1"
MAX_LENGTH = 4096
SDK_MAX_LENGTH = 1 << 22


def referencia(bits):
    if type(bits) is not bytes:
        raise ValueError("input must be bytes")
    n = len(bits)
    if not 2 <= n <= MAX_LENGTH or n % 2 or bits.count(1) != n//2 or bits.count(0) != n//2:
        raise ValueError("invalid or unsupported balanced input")
    # Position i maps to bit i; positive lag is i-j with x[i]=1, x[j]=0.
    x = sum(1 << i for i,b in enumerate(bits) if b)
    z = ((1 << n) - 1) ^ x
    neg = [(z & (x << d)).bit_count() for d in range(n-1,0,-1)]
    pos = [(x & (z << d)).bit_count() for d in range(1,n)]
    return neg + [0] + pos


def verificar(bits, output):
    expected = referencia(bits)
    n = len(bits)
    if type(output) is not bytes or len(output) != 4*(2*n-1):
        raise ValueError("wrong output type or size")
    actual = [v[0] for v in struct.iter_unpack("<I", output)]
    bad = [i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b]
    first = None
    if bad:
        i=bad[0]
        first={"lag":i-(n-1),"expected":expected[i],"actual":actual[i]}
    return {"modelo":MODEL,"estado":"FAIL" if bad else "PASS",
            "longitud":n,"lag_first":1-n,"lag_last":n-1,
            "coeficientes":len(expected),"discrepancias":len(bad),
            "primera_discrepancia":first,"sha256_entrada":hashlib.sha256(bits).hexdigest(),
            "sha256_salida":hashlib.sha256(output).hexdigest(),
            "alcance":"ARTEFACTO_EXACTO","procedencia":"NO_AUTENTICADA",
            "rendimiento":"NO_EVALUADO","novedad":"NO_EVALUADA"}


def _read(path, limit):
    with Path(path).open("rb") as f:
        b=f.read(limit+1)
    if len(b)>limit:
        raise ValueError("file outside full-verification budget")
    return b


def verificar_archivos(input_path, output_path):
    bits=_read(input_path,MAX_LENGTH)
    output=_read(output_path,4*(2*MAX_LENGTH-1))
    return verificar(bits,output)


def comparar_par(bits, candidato, referencia_output, candidato_ns, referencia_ns,
                *, misma_configuracion):
    """A single declared matched pair, not a performance campaign or proof."""
    if misma_configuracion is not True:
        raise ValueError("matched configuration required")
    if any(type(v) is not int or v<=0 for v in (candidato_ns,referencia_ns)):
        raise ValueError("positive integer nanoseconds required")
    c=verificar(bits,candidato)
    r=verificar(bits,referencia_output)
    ok=c["estado"]==r["estado"]=="PASS"
    return {"estado":"PAR_ELEGIBLE" if ok else "FAIL_EXACTITUD",
            "candidato":c,"referencia":r,
            "candidato_ns":candidato_ns,"referencia_ns":referencia_ns,
            "razon_aceleracion":referencia_ns/candidato_ns if ok else None,
            "reduccion_tiempo_pct":100*(referencia_ns-candidato_ns)/referencia_ns if ok else None,
            "configuracion":"DECLARADA_NO_AUTENTICADA",
            "alcance":"PAR_INDIVIDUAL","superioridad_general":"NO_EVALUADA"}
