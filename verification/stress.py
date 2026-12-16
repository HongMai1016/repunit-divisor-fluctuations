"""Pattern-by-pattern falsification tests. Python 3.10+, no project imports."""
from fractions import Fraction as F
from itertools import product
from math import gcd, lcm, prod, isqrt


def check(cond, msg):
    if not cond:
        raise ArithmeticError(msg)


def direct(b, D, limit):
    # Direct enumeration over a complete period, independent of the CRT formula.
    reps=[(b**i-1)//(b-1) for i in range(2,limit+1)]
    period=lcm(D,*reps)
    hist=[0]*(1<<len(reps))
    for x in range(1,period+1):
        if gcd(x,D)==1:
            hist[sum(1<<i for i,v in enumerate(reps) if x%v==0)]+=1
    return [F(x,period) for x in hist]


def patterns(b, D, L):
    # Joint divisibility probabilities for all subsets, via literal integer LCM.
    R={j:(b**j-1)//(b-1) for j in range(1,L+1)}
    pr=[p for p in range(2,D+1) if D%p==0 and all(p%k for k in range(2,isqrt(p)+1))]
    alpha=prod((F(p-1,p) for p in pr),start=F(1))
    N=1<<(L-1)
    den=lcm(*R.values())
    costs=[0]*N
    costs[0]=1
    for s in range(1,N):
        k=(s&-s).bit_length()
        if costs[s&(s-1)] and gcd(R[k+1],D)==1:
            costs[s]=lcm(costs[s&(s-1)],R[k+1])
    mass=[den//cost if cost else 0 for cost in costs]
    # Subset inversion gives the mass of each individual pattern.
    for j in range(2,L+1):
        u=1<<(j-2)
        for i in range(0,N,u*2):
            for k in range(i,i+u):
                mass[k]-=mass[k+u]
    check(sum(mass)==den and min(mass)>=0,"negative mass")
    # Independently compute the cyclotomic factors recursively.
    eligible=0
    deps={}
    w={}
    for j in range(2,L+1):
        bit=1<<(j-2)
        deps[bit]=sum(i for i in w if j%(i.bit_length()+1)==0)
        z,r=divmod(R[j],prod(v for i,v in w.items() if i&deps[bit]))
        check(not r and z>1,(b,j))
        w[bit]=z
        if gcd(R[j],D)==1:
            eligible |= bit
    closures=0
    for s,p in enumerate(mass):
        if (s & ~eligible) or any((s&i) and (deps[i]&~s) for i in w):
            check(p==0,(b,D,s,"illegal"))
            continue
        closures+=1
        cost=prod(v for i,v in w.items() if i&s)
        boundary=[v for i,v in w.items() if eligible&i and not s&i and not deps[i]&~s]
        check(cost==costs[s] and p*cost*prod(boundary)==den*prod(v-1 for v in boundary),
              (b,D,s,"boundary"))
    return ([F(a,den)*alpha for a in mass] if L==4 else mass),closures


def tie_test():
    # Each singleton contributes 1+x. Each chain of length 2 contributes 1+x+x^2.
    tested=0
    for m in range(1,101):
        for pairs in range(m//2+1):
            poly=[1]
            for width in [2]*pairs+[1]*(m-2*pairs):
                out=[0]*(len(poly)+width)
                for i,v in enumerate(poly):
                    for r in range(width+1):
                        out[i+r]+=v
                poly=out
            for h,value in enumerate(poly):
                d=min(h,m-h)
                check(value>=2**(d//2),("old bound",m,pairs,h))
                check(value>=2**(d//4),("swap bound",m,pairs,h))
                tested+=1
    print("Tie tests for all sizes 1..100, chain types and ranks:",tested)


def main():
    small=0
    for b,D in product((2,3,4,5),(1,2,3,5,6,7,11,12,30)):
        check(direct(b,D,4)==patterns(b,D,4)[0],("direct",b,D))
        small+=1
    print("Literal complete periods matched:",small)
    atoms=0
    cases=[(2,1),(2,3),(3,2),(4,35),(5,12),(7,11),(8,210),(10,1),
           (10,210),(10,143),(12,30),(16,105)]
    for b,D in cases:
        data,c=patterns(b,D,13)
        atoms+=len(data)
        print(f"b={b:2}, D={D:3}, admissible={c:4} of {len(data)} patterns")
    data,c=patterns(10,210,22)
    print("Length <=22, b=10, D=210:",len(data),"exact patterns,",c,"admissible")
    print("Total individual patterns (L=13 or 22):",atoms+len(data))
    # Two counterexamples to overstrong auxiliary assertions.
    check((2+1)==(2**2-2+1),"Phi_2(2)=Phi_6(2)")
    check(gcd(11,(10**11+1)//11)==11,"Phi_2(10) and Phi_22(10)")
    print("Negative controls: Phi_2(2)=Phi_6(2)=3; gcd(Phi_2(10),Phi_22(10))=11.")
    tie_test()

if __name__=="__main__":
    main()
