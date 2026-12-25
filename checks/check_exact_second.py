from collections import Counter
from itertools import combinations
from random import Random
import networkx as nx
r=Random(23307)
stats=Counter()
def c(x): return x*(x-1)//2
def upd(t,i,s): t[i]=max(t.get(i,-1),s)
def combine(x,y):
  z={}
  for (g,h),s in x.items():
    for (g2,h2),v in y.items():
      upd(z,(g+g2,h+h2),s+v)
  return z
def audit(G):
  V=frozenset(G); n=len(V)
  B=list(map(frozenset,nx.find_cliques(G)))
  Vn={x: frozenset(G.neighbors(x))|{x} for x in V}
  w=max(map(len,B)); stats['graphs']+=1
  # exact shattering witness graph
  J=nx.Graph()
  for b in B:
    for x,y in combinations(b,2):
      if len({(x in Vn[z],y in Vn[z]) for z in V-b})==4: J.add_edge(x,y)
  Z=set()
  for x,y in sorted(J.edges()):
    if not {x,y}&Z: Z.add(x if r.random()<.5 else y)
  key='marked' if Z else 'ordinary'
  if w==n:
    stats['clique']+=1;return
  stats[key]+=1
  # random maximum-weight clique tree, leaf root
  A=nx.Graph()
  for i,j in combinations(range(len(B)),2): A.add_edge(i,j,weight=len(B[i]&B[j])+.1*r.random())
  T=nx.maximum_spanning_tree(A)
  root=r.choice([i for i in T if T.degree(i)==1])
  D=nx.bfs_tree(T,root)
  S={i: B[i]&B[next(D.predecessors(i))] for i in D if i!=root};S[root]=frozenset()
  Q={i:B[i]-S[i] for i in D}
  sols={}
  for i in reversed(list(D)):
    if i==root:break
    X={v:Vn[v]-B[i] for v in Q[i]-Z}
    groups={f:sorted(x for x in X if X[x]==f) for f in set(X.values()) if f}
    groups[None]=[]
    parent={f:min((g for g in groups if g and f<g),key=len,default=None) for f in groups if f}
    hung={f:[] for f in groups}
    for j in D.successors(i):
      representative=min(Q[j])
      near=min((f for f in groups if f and representative in f),key=len,default=None)
      hung[near].append(j)
    empty=[x for x in X if not X[x]]
    masks={S[i]-Z}
    for x in S[i]-Z:
      masks.add(frozenset(y for y in S[i]-Z if not(Vn[y]<Vn[x] or Vn[y]==Vn[x] and y>=x)))
    def sub(U):
      for j in range(len(U)+1):yield from map(frozenset,combinations(U,j))
    sols[i]={}
    for M in masks:
      for am in sub(S[i]&Z):
        A=M|am
        out=sols[i][A]={}
        for P in sub(Q[i]&Z):
          memo={}
          def inner(f,U,full):
            K=(f,U,full)
            if K in memo: return memo[K]
            best={}
            for t in range(len(groups[f])+1 if full else 1):
              W=U|frozenset(groups[f][:t])
              table={(t,0):0}
              for j in hung[f]:
                actual=(A|P|W)&S[j]
                table=combine(table,{(0,h):s for h,s in sols[j].get(actual,{}).items()})
              for g in parent:
                if parent[g]==f: table=combine(table,inner(g,W,full and t==len(groups[f])))
              for k,s in table.items(): upd(best,k,s)
            memo[K]=best;return best
          for (g,h),s in inner(None,frozenset(),True).items():
            for t in range(len(empty)+1):
              m=g+len(P)+t
              upd(out,m+h,s+c(m)+len(A)*m)
  j=next(D.successors(root))
  opt={}
  for a,t in sols[j].items():
    for h,v in t.items():
      for p in range(len(B[root]-S[j])+1):upd(opt,len(a)+p+h,c(len(a)+p)+v)
  brute=[0]*(n+1)
  ids=sorted(V); edges=[sum(1<<u for u in Vn[v]-{v}) for v in ids]
  counts=[0]*(1<<n)
  for x in range(1,1<<n):
    b=x&-x; rest=x-b
    score=counts[rest]+(rest&edges[b.bit_length()-1]).bit_count()
    counts[x]=score; k=x.bit_count()
    brute[k]=max(brute[k],score)
  for k in range(w+1,n+1):
    assert opt[k]==brute[k],(key,list(G.edges()),Z,k,brute,opt)
    stats[key+'_budgets']+=1
  stats['subsets']+=1<<n
for H in nx.graph_atlas_g():
  if H and nx.is_chordal(H): audit(nx.convert_node_labels_to_integers(H))
print('atlas',stats,flush=True)
for i in range(1500):
  n=r.randint(8,14); G=nx.empty_graph(n)
  for v in range(1,n):
    f=r.choice(list(nx.find_cliques(G.subgraph(range(v)))))
    p=r.random() if i%2 else .92
    G.add_edges_from((u,v) for u in f if r.random()<p)
  audit(G)
print('total',stats,flush=True)
