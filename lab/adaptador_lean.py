"""M04.7: verify provenance and consistency of normalized formal replay evidence.

This module never executes Lean, Nanoda, or user-supplied code. A consistent
report is not a kernel verdict or an authenticated producer attestation.
"""
import hashlib
import json
import re
from pathlib import Path

MODEL = "formal-replay-evidence-v1"
ALLOWED_AXIOMS = frozenset({"propext", "Quot.sound", "Classical.choice"})
ROLES = frozenset({"export", "config", "checker", "log", "inventory"})
MAX_ARTIFACT_BYTES = 256 * 1024 * 1024
MAX_MANIFEST_BYTES = 1024 * 1024
HEX = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"[0-9a-f]{40}")


def _string(v):
    if type(v) is not str or not v.strip() or len(v) > 512:
        raise ValueError("invalid text field")
    return v


def _integer(v, minimum=0, maximum=10**9):
    if type(v) is not int or not minimum <= v <= maximum:
        raise ValueError("invalid integer")
    return v


def _keys(v, keys):
    if type(v) is not dict or set(v) != set(keys):
        raise ValueError("invalid schema")


def _sha(v):
    if type(v) is not str or not HEX.fullmatch(v):
        raise ValueError("invalid SHA256")
    return v


def _digest(path):
    h = hashlib.sha256()
    size = 0
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            size += len(chunk)
            if size > MAX_ARTIFACT_BYTES:
                raise ValueError("artifact exceeds budget")
            h.update(chunk)
    return h.hexdigest(), size


def verificar(manifest, artifacts=None):
    """Check normalized manifest and optionally compare local artifact bytes.

    artifacts maps roles to caller-selected local paths; manifest paths are
    never opened. It is not a parser of native Lean/Nanoda export or logs.
    """
    _keys(manifest, {"modelo","source","checker","targets","declarations",
                     "exit_code","axioms","hard_error","artifacts"})
    if manifest["modelo"] != MODEL:
        raise ValueError("unknown model")
    s = manifest["source"]
    _keys(s, {"repository","commit","lean_version"})
    _string(s["repository"]); _string(s["lean_version"])
    if type(s["commit"]) is not str or not COMMIT.fullmatch(s["commit"]):
        raise ValueError("invalid commit")
    c = manifest["checker"]
    _keys(c, {"name","version","commit"})
    _string(c["version"])
    if c["name"] not in ("Lean4", "Nanoda") or type(c["commit"]) is not str or not COMMIT.fullmatch(c["commit"]):
        raise ValueError("unsupported checker or revision")
    targets = _integer(manifest["targets"],1)
    declarations = _integer(manifest["declarations"],targets)
    exit_code = _integer(manifest["exit_code"],0,255)
    axioms = manifest["axioms"]
    if type(axioms) is not list or len(axioms)>1000 or any(type(a) is not str for a in axioms):
        raise ValueError("invalid axiom inventory")
    if len(set(axioms)) != len(axioms) or type(manifest["hard_error"]) is not bool:
        raise ValueError("invalid axiom policy")
    unknown = sorted(set(axioms)-ALLOWED_AXIOMS)
    refs = manifest["artifacts"]
    _keys(refs, ROLES)
    for r in refs.values():
        _keys(r, {"sha256","bytes"})
        _sha(r["sha256"])
        if r["bytes"] is not None:
            _integer(r["bytes"],1,MAX_ARTIFACT_BYTES)
    if artifacts is None:
        artifacts = {}
    if type(artifacts) is not dict or not set(artifacts)<=ROLES:
        raise ValueError("unknown artifact role")
    checked = {}
    for role in sorted(ROLES):
        if role not in artifacts:
            checked[role] = "PENDIENTE"
            continue
        actual, size = _digest(artifacts[role])
        expected = refs[role]
        checked[role] = ("COINCIDE" if size>0 and actual==expected["sha256"]
                         and (expected["bytes"] is None or size==expected["bytes"])
                         else "NO_COINCIDE")
    integrity = ("FAIL" if "NO_COINCIDE" in checked.values() else
                 "PASS" if all(v=="COINCIDE" for v in checked.values()) else "PARCIAL")
    policy = exit_code==0 and not unknown and manifest["hard_error"]
    digest=hashlib.sha256(json.dumps(manifest,sort_keys=True,separators=(",",":"),
                                     allow_nan=False).encode()).hexdigest()
    return {"modelo":MODEL,"integridad_artefactos":integrity,"artefactos":checked,
            "politica_declarada":"COMPATIBLE" if policy else "NO_COMPATIBLE",
            "axiomas_no_permitidos":unknown,"objetivos_declarados":targets,
            "declaraciones_declaradas":declarations,"sha256_registro":digest,
            "replay_independiente":"NO_EJECUTADO",
            "demostracion_formal":"NO_VERIFICADA_POR_OSL",
            "vinculo_enunciados":"NO_VERIFICADO",
            "autenticidad_productor":"NO_VERIFICADA",
            "alcance_implementacion_nativa":"NO_EVALUADO",
            "novedad":"NO_EVALUADA"}


def leer_manifest(path):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError("duplicate JSON key")
            d[k]=v
        return d
    def bad(v): raise ValueError("nonfinite constant")
    with Path(path).open("rb") as f:
        raw=f.read(MAX_MANIFEST_BYTES+1)
    if len(raw)>MAX_MANIFEST_BYTES:
        raise ValueError("manifest exceeds budget")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=bad)
