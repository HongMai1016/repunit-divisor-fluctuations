"""Moving-window enclosures for the decimal example. Python 3.10+, standard library.
Run from any directory. No import from the earlier optimization program.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations
from math import prod, gcd, lcm, comb
from pathlib import Path
import csv

ALPHA = F(8,35)
HERE = Path(__file__).resolve().parent

def check(ok, why):
    if not ok:
        raise ArithmeticError(why)

def R(j):
    return (10**j-1)//9

def divs(j):
    return [d for d in range(1,j+1) if j%d==0]

def finite_model(L=28):
    # Route A. Exact histogram over one period by subset expansion of
    # product(1 + (x-1) 1_{R_j | m}). No cyclotomic factorization used.
    ids = [j for j in range(2,L+1) if j%3]
    N = len(ids)
    period = lcm(*map(R,ids))
    check(gcd(period,210)==1, "conditioning")
    sums = [0]*(N+1)
    for k in range(N+1):
        for ss in combinations(ids,k):
            sums[k] += period//lcm(*map(R,ss))
    hist = [sum((-1)**(j-k)*comb(j,k)*sums[j] for j in range(k,N+1))
            for k in range(N+1)]
    # Route B. Closed sets and minimal missing lengths, conditional on (m,210)=1.
    w = {1:9}
    parents = {}
    for i in ids:
        D = set(divs(i))-{i}
        w[i], rem = divmod(10**i-1,prod(w[j] for j in D))
        check(rem==0 and w[i]>1, i)
        parents[i] = D-{1}
    patterns = [frozenset()]
    for j in ids:
        patterns += [s|{j} for s in patterns if parents[j]<=s]
    counts = [0]*(N+1)
    for s in patterns:
        bd = [j for j in ids if j not in s and parents[j]<=s]
        cost = prod(w[j] for j in s)
        check(cost==lcm(*map(R,s)),s)
        check(all(gcd(w[i],w[j])==1 for i,j in combinations(bd,2)),bd)
        den = cost*prod(w[j] for j in bd)
        check(period%den==0, (s,bd))
        counts[len(s)] += (period//den)*prod(w[j]-1 for j in bd)
    check(hist==counts and sum(counts)==period, "histogram mismatch")
    # Negative control: weights at comparable indices need not be coprime.
    check(gcd(w[2],w[22])==11, "shared factor 11")
    print(f"L={L}: {1<<N} subsets, {len(patterns)} closed sets, {N+1} histogram bins agree exactly.")
    print("Non-coprime control: gcd(Phi_2(10),Phi_22(10)) = 11.")
    return hist,period

def layers(H):
    # Factor the indices by a sieve. Direct geometric products avoid log rounding.
    limit = 2*H*H
    phi = list(range(limit+1))
    for p in range(2,limit+1):
        if phi[p]==p:
            for m in range(p,limit+1,p):
                phi[m] -= phi[m]//p
    data = defaultdict(dict)
    for m in range(2,limit+1):
        if m%3==0 or phi[m]>H:
            continue
        # Compute w_m independently as R_m / lcm(R_d: d|m, d<m).
        w,rem=divmod(R(m),lcm(*(R(d) for d in divs(m) if d<m)))
        check(rem==0 and w>1,m)
        data[phi[m]][m]=w
    return data

def band_poly(cost):
    # Polynomial times common denominator. A pair (j,2j) has the three
    # possibilities empty, j only, both. Also compute the minimum by cardinality.
    poly, best = [1],[1]
    for j,u in sorted(cost.items()):
        if j%2==0 and j//2 in cost:
            continue
        options = (1,u,u*cost[2*j]) if 2*j in cost else (1,u)
        size=len(poly)+len(options)-1
        coeff, minimum = [0]*size,[None]*size
        for k,b in enumerate(options):
            mult=options[-1]//b
            for a,v in enumerate(poly):
                i=a+k
                coeff[i]+=v*mult
                x=best[a]*b
                if minimum[i] is None or x<minimum[i]:
                    minimum[i]=x
        poly,best=coeff,minimum
    check(len(poly)==len(cost)+1 and poly[0]==prod(cost.values()),"bad polynomial")
    return poly,best

def bounds(t,levels,lower=None):
    # Require all phi <= lo and exclude all phi > hi. Bound omitted
    # configurations by their positive generating function at z=10^t.
    lo=2*t//3 if lower is None else lower
    hi=2*lo+1
    check(lo<t<=hi and hi<2*(lo+1),t)
    band={j:w for d,row in levels.items() if lo<d<=hi for j,w in row.items()}
    for i,j in combinations(band,2):
        x,y=sorted((i,j))
        if y%x==0: check(y==2*x and x%2==1,(x,y))
    low=sum(len(row) for d,row in levels.items() if d<=lo)
    earlier=sum(len(row) for d,row in levels.items() if lo<d<t)
    coeff,best=band_poly(band)
    z=10**t
    value=0
    for a in reversed(coeff):
        value=value*z+a
    delta=F(5*lo**2,10**(t-lo))+F(8*(hi+1)**2,10**(hi+1-t))
    tail=F(8*(lo+1)**2,10**(lo+1))
    if delta>=1:
        return
    for rank in range(1,len(levels[t])+1):
        k=earlier+rank
        n=1+low+k
        # The lower factor is a union bound over minimal missing indices.
        main=F(best[k]*coeff[k],coeff[0])
        extra=F(best[k]*value,coeff[0]*z**k)*delta/(1-delta)
        yield n,rank,ALPHA*main*(1-tail),ALPHA*(main+extra)

def outward(v, up, places=10):
    z = 10**places
    k = (z*v.numerator+(v.denominator-1 if up else 0))//v.denominator
    return f"{k//z}.{k%z:0{places}d}"

def run():
    hist,period=finite_model()
    # The probability of any length >28 is at most sum 10^(1-j).
    error=F(10,9*10**28)
    first=[1,11,1111,11111111,112222222211]
    print("Short-length check. Rigorous intervals for Q_n with n=1..5:")
    for i,b in enumerate(first):
        truth=F(hist[i],period)
        print(i+1,outward(ALPHA*b*(truth-error),False),outward(ALPHA*b*(truth+error),True))
    end=144
    levels=layers(2*(2*end//3)+1)
    rows=[]
    for t in sorted(levels):
        if 30<=t<=end:
            shifted = {n:(a,b) for n,r,a,b in bounds(t,levels,2*t//3-1)}
            for n,r,a,b in bounds(t,levels):
                check(0<a<=b,(t,n))
                c,d=shifted[n]
                check(max(a,c)<=min(b,d),("incompatible intervals",n))
                rows.append((n,t,r,len(levels[t]),outward(a,False),outward(b,True)))
    check(all(b[0]==a[0]+1 for a,b in zip(rows,rows[1:])), "nonconsecutive")
    with (HERE/"previous.csv").open("w",encoding="utf-8",newline="") as out:
        w=csv.writer(out,lineterminator="\n")
        w.writerow(('n','totient','rank_in_block','block_size','Q_lower','Q_upper'))
        w.writerows(rows)
    print(f"Band bounds: n={rows[0][0]}..{rows[-1][0]}, {len(rows)} certified rows.")
    print("Every row overlaps the enclosure from the shifted window.")
    print("Largest lower bound:",max(rows,key=lambda row:F(row[4])))
    print("Smallest upper bound:",min(rows,key=lambda row:F(row[5])))

if __name__=="__main__":
    run()
