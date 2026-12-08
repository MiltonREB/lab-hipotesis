"""Exact root certificates D39/D40. No global coverage assertion."""
from itertools import combinations
from math import comb
from collections import Counter


def verificar_raiz(n, h, x, z, cert):
    if any(type(v) is not int for v in (n,h,x,z)) or not 2<=n<=128 or n%2 or not 0<=h<=n//2 or min(x,z)<0 or x&z or (x|z)>>n:
        raise ValueError('region invalida')
    f=[i for i in range(n) if not ((x|z)>>i&1)]
    u=n//2-x.bit_count()
    if not 0<=u<=len(f):
        raise ValueError('region sin balance')
    if type(cert) is not dict or set(cert)!={'level','kind','weights','margin'}:
        raise ValueError('esquema')
    level,kind=cert['level'],cert['kind']
    if type(level) is not int or level not in (38,40) or kind not in ('box','cardinality') or (kind=='cardinality' and level!=38):
        raise ValueError('nivel o tipo')
    keys=[(i,) for i in f]+(list(combinations(f,2)) if level==40 else [])
    rows=[]
    def row(a,b): rows.append((a,b))
    def eq(a,b): row(a,b);row({k:-v for k,v in a.items()},-b)
    eq({(i,):1 for i in f},u)
    free=set(f)
    for d in range(1,n):
        for s in (d,-d):
            a=Counter();const=0
            for i in range(n):
                j=i+s
                if not 0<=j<n or z>>i&1 or x>>j&1: continue
                if x>>i&1:
                    const+=1
                    if j in free:a[(j,)]-=1
                elif j not in free:a[(i,)]+=1
                elif level==40:
                    a[(i,)]+=1;a[tuple(sorted((i,j)))]-=1
            row(a,h-const)
    if level==40:
        for i,j in combinations(f,2):
            row({(i,j):1,(i,):-1},0);row({(i,j):1,(j,):-1},0);row({(i,):1,(j,):1,(i,j):-1},1)
        for i in f: eq({**{tuple(sorted((i,j))):1 for j in f if j!=i},(i,):1-u},0)
    weights=cert['weights'];seen=set();coef=Counter();rhs=0
    if type(weights) is not list or not weights or len(weights)>len(rows): raise ValueError('pesos')
    for pair in weights:
        if type(pair) is not list or len(pair)!=2: raise ValueError('peso')
        i,v=pair
        if type(i) is not int or type(v) is not int or not 0<=i<len(rows) or not 0<v<=10**18 or i in seen: raise ValueError('peso invalido')
        seen.add(i);a,b=rows[i];rhs+=v*b
        for k,w in a.items():coef[k]+=v*w
    vals=[coef[k] for k in keys]
    margin=(sum(sorted(vals)[:u]) if kind=='cardinality' else sum(min(0,v) for v in vals))-rhs
    if type(cert['margin']) is not int or margin<=0 or margin!=cert['margin']: raise ValueError('margen falso')
    return {'estado':'EXCLUSION_REGIONAL_VERIFICADA','n':n,'h':h,'balanceadas':comb(len(f),u),'margen':margin,'alcance':'REGION','optimalidad_global':'NO_EVALUADA'}
