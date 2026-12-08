"""M04.6: independent small-state simulator audit (not native PRDU-Q)."""
import hashlib
import json
import math
from pathlib import Path

MODEL = "pure-state-gates-lsb-v1"
MAX_QUBITS = 8
MAX_GATES = 1000
MAX_BYTES = 256 * 1024
TOL = 1e-9
H = math.sqrt(0.5)


def _qubit(q, n):
    if type(q) is not int or not 0 <= q < n:
        raise ValueError("invalid qubit index")
    return q


def _initial(n, gates):
    if type(n) is not int or not 1 <= n <= MAX_QUBITS:
        raise ValueError("unsupported qubit count")
    if type(gates) is not list or len(gates) > MAX_GATES:
        raise ValueError("invalid circuit length")
    state = [0j] * (1 << n)
    state[0] = 1+0j
    return state


def referencia(n, gates):
    """Basis index uses qubit 0 as the least significant bit."""
    state = _initial(n, gates)
    for g in gates:
        if type(g) is not dict or type(g.get("gate")) is not str:
            raise ValueError("invalid gate")
        name = g["gate"]
        if name == "CX":
            if set(g) != {"gate", "control", "target"}:
                raise ValueError("invalid CX")
            c = _qubit(g["control"], n)
            t = _qubit(g["target"], n)
            if c == t:
                raise ValueError("control equals target")
            for i in range(len(state)):
                if i & (1 << c) and not i & (1 << t):
                    j = i | (1 << t)
                    state[i], state[j] = state[j], state[i]
        elif name in {"X", "Z", "H", "S", "T"}:
            if set(g) != {"gate", "target"}:
                raise ValueError("invalid single-qubit gate")
            t = _qubit(g["target"], n)
            mask = 1 << t
            for i in range(len(state)):
                if i & mask:
                    continue
                j = i | mask
                a, b = state[i], state[j]
                if name == "X":
                    state[i], state[j] = b, a
                elif name == "Z":
                    state[j] = -b
                elif name == "H":
                    state[i], state[j] = (a+b)*H, (a-b)*H
                elif name == "S":
                    state[j] = 1j*b
                else:
                    state[j] = complex(H, H)*b
        else:
            raise ValueError("unsupported gate")
    return state


def _decode(raw, size):
    if type(raw) is not list or len(raw) != size:
        raise ValueError("wrong state length")
    out = []
    for pair in raw:
        if type(pair) is not list or len(pair) != 2:
            raise ValueError("amplitude must be [real, imag]")
        if any(type(v) not in (int, float) or not -2 <= v <= 2 or not math.isfinite(v) for v in pair):
            raise ValueError("invalid amplitude")
        out.append(complex(*pair))
    return out


def verificar(n, gates, amplitudes):
    expected = referencia(n, gates)
    actual = _decode(amplitudes, len(expected))
    norm = math.fsum(abs(a)**2 for a in actual)
    # Compare up to a global phase only; probability comparison alone is insufficient.
    inner = sum(e.conjugate()*a for e,a in zip(expected,actual))
    phase = inner/abs(inner) if abs(inner) > 0 else 1+0j
    error = max(abs(a-phase*e) for e,a in zip(expected,actual))
    norm_error = abs(norm-1)
    probability_error = max(abs(abs(a)**2-abs(e)**2) for e,a in zip(expected,actual))
    passed = norm_error <= TOL and error <= TOL and probability_error <= TOL
    canonical = {"modelo": MODEL, "qubits": n, "gates": gates, "amplitudes": amplitudes}
    digest = hashlib.sha256(json.dumps(canonical, sort_keys=True, separators=(",",":"),
                                     allow_nan=False).encode()).hexdigest()
    return {"modelo":MODEL,"estado":"PASS" if passed else "FAIL",
            "qubits":n,"dimension":len(expected),"compuertas":len(gates),
            "tolerancia_absoluta":TOL,"norma_cuadrada":norm,
            "error_normalizacion":norm_error,"error_amplitud_fase_global":error,
            "error_probabilidad":probability_error,"sha256_registro":digest,
            "alcance":"SIMULACION_CLASICA_NUMERICA","procedencia":"NO_AUTENTICADA",
            "hardware_cuantico":"NO_EVALUADO","rendimiento":"NO_EVALUADO",
            "novedad":"NO_EVALUADA"}


def importar(path):
    def unique(pairs):
        out = {}
        for k,v in pairs:
            if k in out:
                raise ValueError("duplicate JSON key")
            out[k] = v
        return out
    def bad_constant(v):
        raise ValueError("nonfinite JSON constant")
    with Path(path).open("rb") as f:
        raw = f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError("file exceeds budget")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=bad_constant)
    if type(obj) is not dict or set(obj)!={"modelo","qubits","gates","amplitudes"} or obj["modelo"]!=MODEL:
        raise ValueError("unsupported model")
    result = verificar(obj["qubits"],obj["gates"],obj["amplitudes"])
    result["sha256_archivo"] = hashlib.sha256(raw).hexdigest()
    return result
