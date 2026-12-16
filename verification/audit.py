"""Global enclosures and comparison with the moving-window calculation. Python >= 3.10."""
from math import prod, gcd, isqrt, lcm
from itertools import combinations
from fractions import Fraction as F
from pathlib import Path
from collections import defaultdict
import csv

ROOT = Path(__file__).resolve().parent
H = 200
ALPHA = F(8,35)

def require(test, detail):
    if not test:
        raise ArithmeticError(detail)

def prime_list(n):
    return [p for p in range(2,n+1)
            if all(p % d for d in range(2,isqrt(p)+1))]

def totient_list(limit):
    # Multiplicative enumeration: every prime in an index has p-1 <= limit.
    # Visit prime powers in increasing prime order. The p=2 branch may cost 1.
    primes = prime_list(limit+1)
    out = {}
    def visit(start,j,s):
        if j != 1:
            require(j not in out,j)
            out[j] = s
        for pos in range(start,len(primes)):
            p = primes[pos]
            v = s*(p-1)
            if v>limit:
                break
            m = j*p
            while v<=limit:
                visit(pos+1,m,v)
                m *= p
                v *= p
    visit(0,1,1)
    return out

def weight(j,b):
    # Möbius product, with squarefree divisors generated directly.
    ds=[(1,1)]
    for p in prime_list(j):
        if j%p==0:
            ds += [(d*p,-a) for d,a in ds]
    u=prod(b**(j//d)-1 for d,a in ds if a==1)
    v=prod(b**(j//d)-1 for d,a in ds if a==-1)
    w,r=divmod(u,v)
    require(w>1 and not r,(b,j))
    return w

def exact_minima(layers,w):
    # Exhaustive subsets of each tie. No greedy selection or window algorithm.
    ans={1:(1,0,0,0)}
    count=1
    cost=1
    for t in sorted(layers):
        row=layers[t]
        for r in range(1,len(row)+1):
            best=min(prod(w[i] for i in S)
                     for S in combinations(row,r)
                     if all(j%i or i in S for i in row for j in S))
            ans[count+r]=(cost*best,t,r,len(row))
        count+=len(row)
        cost*=prod(w[i] for i in row)
    return ans

def series(layers,w):
    # Constant coefficient is the common denominator, so arithmetic is integral.
    p=[1]
    for row in layers.values():
        # Form one polynomial by direct subset enumeration in each level.
        q=[]
        for r in range(0,len(row)+1):
            q.append(sum(prod(w[i] for i in row if i not in S)
                         for S in combinations(row,r)
                         if all(j%i or i in S for i in row for j in S)))
        a=[0]*(len(p)+len(q)-1)
        for i,x in enumerate(p):
            for j,y in enumerate(q):
                a[i+j]+=x*y
        p=a
    require(p[0]==prod(w.values()) and p[-1]==1,"end coefficients")
    return p

def error_units(t,phi,w):
    # Round positive terms upwards. Denominator 10^90 and integer ceiling.
    z=10**t
    scale=10**90
    def up(a,b):
        return -((-a*scale)//b)
    # Loss from the boundary product for finite indices.
    bd=sum(up(1,w[i]+z) for i in phi)
    bad=0
    for i in phi:
        for j in phi:
            if j%i==0 and phi[i]<phi[j]:
                bad+=up(w[i]*z,(z+w[i])*(z+w[j]))
    tail=up(8*(H+1)**2,10**(H+1-t))
    require(2*tail<scale,"tail too large")
    return prod(z+v for v in w.values()),F(bad+bd+tail,scale),F(2*tail,scale)

def bound_fmt(y,upper,places=15):
    r=10**places
    a,b=divmod(y.numerator*r,y.denominator)
    a+=int(upper and b!=0)
    return f"{a//r}.{a%r:0{places}d}"

def compare():
    phi={j:s for j,s in totient_list(H).items() if j%3}
    layers=defaultdict(list)
    for j,s in phi.items():
        layers[s].append(j)
    w={j:weight(j,10) for j in phi}
    minima=exact_minima(layers,w)
    P=series(layers,w)
    with (ROOT/"previous.csv").open(encoding="utf-8") as f:
        old=list(csv.DictReader(f))
    require([int(d["n"]) for d in old]==list(range(33,163)), "index range")
    cache={}
    results=[]
    for row in old:
        n=int(row["n"])
        B,t,h,m=minima[n]
        require((t,h,m)==tuple(int(row[c]) for c in ("totient","rank_in_block","block_size")),n)
        if t not in cache:
            cache[t]=error_units(t,phi,w)
        full,loss,gain=cache[t]
        # Avoid expensive big-rational reduction; rigorous directed rounding.
        scale=10**55
        lo,r=divmod(B*P[n-1]*scale,P[0])
        hi=lo+int(bool(r))
        U=F(1+(B*full*scale)//(P[0]*10**(t*(n-1))),scale)
        a=ALPHA*(F(lo,scale)-U*loss)
        b=ALPHA*(F(hi,scale)+U*gain)
        A,C=F(row["Q_lower"]),F(row["Q_upper"])
        require(0<A<=a<=b<=C,("interval containment failed",n))
        results.append((n,t,bound_fmt(a,False),bound_fmt(b,True),int(A<=a<=b<=C)))
    with (ROOT/"global.csv").open("w",newline="",encoding="ascii") as f:
        writer=csv.writer(f)
        writer.writerow(("n","t","new_lower","new_upper","nested_before_rounding"))
        writer.writerows(results)
    print(f"Full cutoff H={H}, {len(w)} eligible indices excluding 1.")
    print(f"Previous rows matched: {len(results)}; subset of previous enclosure: {sum(r[-1] for r in results)}.")
    for r in results:
        if r[0] in (33,85,135,139,162):
            print(r)

if __name__=="__main__":
    compare()
