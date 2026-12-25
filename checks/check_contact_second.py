from collections import Counter
from itertools import combinations
from random import Random
import networkx as nx
r=Random(23309)
stats=Counter()
def test(G):
    n=G.number_of_nodes()
    s=n//2
    assert n%2==0 and all(G.degree(v)==3 for v in G) and nx.is_connected(G)
    E=[(1<<x)|(1<<y) for x,y in G.edges()]
    best=[0]*(n+1)
    incidence=[0]*(5*s+1)
    # for a given left side, the optimal right-side choice simply takes edges by # selected endpoints
    for a in range(1<<n):
        hits=[(a&e).bit_count() for e in E]
        p=a.bit_count()
        best[p]=max(best[p],hits.count(2))
        score=0
        for q,h in enumerate(sorted(hits,reverse=True),start=1):
            score+=h
            incidence[p+q]=max(incidence[p+q],score)
    b=3*s-2*best[s]
    if s%2==0:
        q=3*s//2
        mu=next(p for p,c in enumerate(best) if c>=q)
        assert b<=6*(mu-s) and 2*(mu-s)<=b,(s,mu,b)
        stats['dual_half']+=1
    for l in range(1,3*s//2+1):
        enough=(best[s]>=l)
        mu=next(p for p,c in enumerate(best) if c>=l)
        assert enough==(mu<=s)
        assert enough==(incidence[s+l]>=2*l)
        stats['thresholds']+=1
    stats['graphs']+=1; stats['subsets']+=1<<n
for G in nx.graph_atlas_g():
    if G and nx.is_connected(G) and all(G.degree(v)==3 for v in G):test(nx.convert_node_labels_to_integers(G))
for n in (8,10,12,14):
    for i in range(50):
        G=nx.random_regular_graph(3,n,seed=r)
        if nx.is_connected(G):test(G)
print(stats)
