import itertools
import json
import math
import random
import tempfile
import unittest
from pathlib import Path
from lab.adaptador_q import MODEL, referencia, verificar, importar, MAX_QUBITS, MAX_GATES

H=math.sqrt(0.5)
MATRICES={"X":((0,1),(1,0)), "Z":((1,0),(0,-1)),
          "H":((H,H),(H,-H)), "S":((1,0),(0,1j)),
          "T":((1,0),(0,complex(H,H)))}


def amplitudes(state):
    return [[a.real,a.imag] for a in state]


def directo(n,gates):
    """Dense matrix-vector oracle, constructed from basis matrix elements."""
    size=1<<n
    state=[1+0j]+[0j]*(size-1)
    for g in gates:
        t=g["target"]
        if g["gate"]=="CX":
            def entry(i,j):
                return int(i==(j^(1<<t) if j&(1<<g["control"]) else j))
        else:
            m=MATRICES[g["gate"]]
            def entry(i,j):
                return m[(i>>t)&1][(j>>t)&1] if (i&~(1<<t))==(j&~(1<<t)) else 0
        state=[sum(entry(i,j)*state[j] for j in range(size)) for i in range(size)]
    return state


class TestQ(unittest.TestCase):
    def test_bell(self):
        g=[{"gate":"H","target":0},{"gate":"CX","control":0,"target":1}]
        self.assertEqual(verificar(2,g,amplitudes([H,0j,0j,H]))["estado"],"PASS")
        self.assertEqual(verificar(2,g,amplitudes([H,0j,0j,-H]))["estado"],"FAIL")

    def test_ghz_endian(self):
        g=[{"gate":"H","target":0},{"gate":"CX","control":0,"target":1},
           {"gate":"CX","control":1,"target":2}]
        self.assertEqual(verificar(3,g,amplitudes([H]+[0j]*6+[H]))["estado"],"PASS")
        self.assertEqual(referencia(3,[{"gate":"X","target":2}]),
                         [0j,0j,0j,0j,1+0j,0j,0j,0j])

    def test_global_vs_relative_phase(self):
        g=[{"gate":"H","target":0}]
        self.assertEqual(verificar(1,g,amplitudes([1j*H,1j*H]))["estado"],"PASS")
        self.assertEqual(verificar(1,g,amplitudes([H,-H]))["estado"],"FAIL")
        self.assertEqual(verificar(1,g,amplitudes([H,1j*H]))["estado"],"FAIL")

    def test_oraculo(self):
        rng=random.Random(606012)
        count=0
        for n in range(1,5):
            options=[{"gate":name,"target":t} for name,t in itertools.product(MATRICES,range(n))]
            options += [{"gate":"CX","control":c,"target":t} for c,t in itertools.permutations(range(n),2)]
            for _ in range(32):
                g=[rng.choice(options) for _ in range(12)]
                r=verificar(n,g,amplitudes(directo(n,g)))
                self.assertEqual(r["estado"],"PASS")
                self.assertEqual(r["hardware_cuantico"],"NO_EVALUADO")
                count+=1
        self.assertEqual(count,128)

    def test_limites(self):
        for n,g in [(0,[]),(True,[]),(MAX_QUBITS+1,[]),
                    (1,[{"gate":"X","target":0}]*(MAX_GATES+1)),
                    (1,[{"gate":"X","target":True}]),(1,[{"gate":"Y","target":0}]),
                    (1,[{"gate":"CX","control":0,"target":0}])]:
            with self.subTest(n=n),self.assertRaises(ValueError):
                referencia(n,g)
        self.assertEqual(len(referencia(MAX_QUBITS,[])),256)

    def test_amplitudes_invalidas(self):
        for a in ([[1,0]],[[float("nan"),0],[0,0]],[[True,0],[0,0]],
                  [[1e100,0],[0,0]],[[0,0,0],[0,0]]):
            with self.subTest(a=a),self.assertRaises(ValueError): verificar(1,[],a)
        self.assertEqual(verificar(1,[],[[0,0],[0,0]])["estado"],"FAIL")
        self.assertEqual(verificar(1,[],[[1.01,0],[0,0]])["estado"],"FAIL")

    def test_importacion(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"record.json"
            p.write_text(json.dumps({"modelo":MODEL,"qubits":1,"gates":[],
                                     "amplitudes":[[1,0],[0,0]]}),encoding="utf-8")
            r=importar(p)
            self.assertEqual(r["estado"],"PASS")
            self.assertEqual(len(r["sha256_archivo"]),64)
            self.assertEqual(r["novedad"],"NO_EVALUADA")
            p.write_text('{"qubits":1,"qubits":2}',encoding="utf-8")
            with self.assertRaises(ValueError): importar(p)


if __name__=="__main__": unittest.main()
