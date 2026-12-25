"""Verify the two degree-bound reductions on small connected cubic graphs.

The union and centre-subset optimizations run independently. At fixed centre
subset all private cliques have equal sizes, so the highest external degrees
are filled first. Convexity leaves at most one partially filled clique.
"""
from collections import Counter
from itertools import combinations
from math import comb
import json
import networkx as nx


def graphs():
    # Full atlas up to 7 vertices, then five distinct cubic graphs on 8 vertices.
    for G in nx.graph_atlas_g():
        if len(G) and set(dict(G.degree).values()) == {3} and nx.is_connected(G):
            yield G
    more = []
    for seed in range(500):
        G = nx.random_regular_graph(3,8,seed=seed)
        if nx.is_connected(G) and not any(nx.is_isomorphic(G,H) for H in more):
            more.append(G)
            yield G
    assert len(more)==5


def families(G):
    s=len(G)//2
    edges=sorted(G.edges())
    yield 2,2*s,[(1<<x)|(1<<y) for x,y in edges]
    A=[0]*(5*s)
    for i,(x,y) in enumerate(edges):
        A[x] |= 1<<(3*i)
        A[y] |= 1<<(3*i+1)
        A[2*s+i]=7<<(3*i)
    yield 3,9*s,A


def structure(H,A,a):
    leaves=[{t & row for t in A if t!=row} | {row} for row in A]
    assert len(set(A))==len(A) and all(x.bit_count()==a for x in A)
    assert max(sum(t >> i & 1 for t in A) for i in range(H))==5-a
    shattered=False
    for rows in [set(A)]+leaves:
        for size in (2,3):
            for xyz in combinations(range(H),size):
                sub=sum(1<<x for x in xyz)
                if len({r&sub for r in rows})==1<<size:
                    assert size==2
                    shattered=True
        # For the centre and every leaf bag, a sufficient all-orders bound for D <= 1.
        dist=max((x^y).bit_count() for x in rows for y in rows)
        assert len(rows)*dist<=32*H
    assert shattered


def union_minima(A):
    n=len(A)
    costs=[1<<30]*(n+1)
    def walk(i,size,coverage):
        if i==n:
            costs[size]=min(costs[size],coverage.bit_count())
        else:
            walk(i+1,size,coverage)
            walk(i+1,size+1,coverage | A[i])
    walk(0,0,0)
    return costs


def direct(H,A,P,targets):
    c=[comb(x,2) for x in range(max(P,H)+1)]
    answers={k:0 for k in targets}
    for X in range(1<<H):
        x=X.bit_count()
        hits=sorted(((X&row).bit_count() for row in A),reverse=True)
        for k in answers:
            full,part=divmod(k-x,P)
            value=c[x]+full*c[P]+P*sum(hits[:full])+c[part]+part*hits[full]
            answers[k]=max(answers[k],value)
    return answers


def main():
    stats=Counter()
    for G in graphs():
        stats['sources']+=1
        s=len(G)//2
        top=max(G.subgraph(S).number_of_edges() for S in combinations(G,s))
        for a,H,A in families(G):
            P=2*H
            structure(H,A,a)
            mu=union_minima(A)
            stats['constructions']+=1
            stats['arm_subsets']+=1<<len(A)
            targets={}
            for ell in range(1,3*s//2+1):
                r,t=(ell,s) if a==2 else (s+ell,3*s+ell)
                assert (mu[r]<=t)==(top>=ell)
                k=r*P+t
                W=r*(comb(P,2)+a*P)+comb(t,2)
                targets[k]=W-max(0,mu[r]-t)*(P-mu[r]+a)
                assert (targets[k]>=W)==(top>=ell)
                stats['thresholds']+=1
            if H<=18:
                assert direct(H,A,P,targets)==targets
                stats['centre_subsets']+=1<<H
                stats['direct_optima']+=len(targets)
    print(json.dumps(dict(networkx=nx.__version__,counts=stats,status='PASS'),indent=2))


if __name__=='__main__':
    main()
