"""Independent implementation of the V10 separator/laminar DP, with witnesses.

Requires Python 3.10+ and NetworkX. All budgets are checked against a separate
subset enumeration. Input vertices have consecutive labels starting at 0.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from random import Random
import json
import networkx as nx


def mask(vertices):
    return sum(1 << v for v in vertices)


def bits(a):
    while a:
        t = a & -a
        yield t.bit_length() - 1
        a ^= t


def parts(a):
    b = a
    while b:
        yield b
        b = (b-1) & a
    yield 0


def choose2(n):
    return n*(n-1)//2


def put(table, key, score, witness):
    table[key] = max(table.get(key, (-1, 0)), (score, witness))


def join(A, B):
    out = {}
    for (a, b), (v, x) in A.items():
        for (c, d), (w, y) in B.items():
            assert not x & y
            put(out, (a+c,b+d), v+w, x|y)
    return out


def solve_all(G, counters, flip=False):
    n = len(G)
    if not n:
        return {0:(0,0)}
    full = (1 << n)-1
    closed = [mask(G[v]) | (1 << v) for v in range(n)]
    bags = sorted(mask(c) for c in nx.find_cliques(G))
    # Locate shattered pairs from all four patterns, independently of the DP.
    edges = set()
    for B in bags:
        for x, y in combinations(bits(B), 2):
            pair = (1 << x) | (1 << y)
            if len({closed[v] & pair for v in bits(full ^ B)}) == 4:
                edges.add((x,y))
    Z = 0
    for x, y in sorted(edges, reverse=flip):
        if not (Z >> x & 1 or Z >> y & 1):
            Z |= 1 << (y if flip else x)
    assert all((Z >> x & 1 or Z >> y & 1) for x,y in edges)
    counters['with_conflict' if Z else 'd_at_most_1'] += 1
    largest = max(bags, key=int.bit_count)
    omega = largest.bit_count()
    answers = {k:(choose2(k), mask(list(bits(largest))[:k])) for k in range(omega+1)}
    if len(bags) == 1:
        return answers
    weighted = nx.Graph()
    weighted.add_weighted_edges_from((x,y,(x&y).bit_count()) for x,y in combinations(bags,2))
    T = nx.maximum_spanning_tree(weighted)
    root = sorted(B for B in bags if T.degree(B) == 1)[-1 if flip else 0]
    parent = {root:0}
    parent.update({c:p for p,c in nx.bfs_edges(T,root)})
    S = {B:B&p for B,p in parent.items()}
    assert sum(s.bit_count() for s in S.values()) == sum(b.bit_count() for b in bags)-n
    tables = {}
    for B in reversed(list(parent)[1:]):
        sep = S[B]
        unc = sep & ~Z
        omitted = {0}
        for x in bits(unc):
            omitted.add(mask(v for v in bits(unc) if not closed[v] & ~closed[x]
                             and (closed[v] != closed[x] or v >= x)))
        domain = {(unc ^ skip) | z for skip in omitted for z in parts(sep & Z)}
        intro = B & ~sep
        groups = defaultdict(list)
        for v in bits(intro & ~Z):
            groups[closed[v] & ~B].append(v)
        free = groups.pop(0, [])
        roots = defaultdict(list)
        ancestors = {}
        for X in groups:
            upper = sorted((Y for Y in groups if X != Y and not X & ~Y),
                           key=int.bit_count, reverse=True)
            roots[upper[-1] if upper else 0].append(X)
            ancestors[X] = [v for Y in upper for v in groups[Y]]
            for Y in groups:
                assert not (X & Y and X & ~Y and Y & ~X)
        attached = defaultdict(list)
        for child in T[B]:
            if child == parent[B]:
                continue
            z = next(bits(child & ~B))
            chain = [X for X in groups if X >> z & 1]
            assert mask(v for X in chain for v in groups[X]) == (S[child] & intro & ~Z)
            attached[min(chain, key=int.bit_count, default=0)].append(child)
        table = {A:{} for A in domain}
        for A in domain:
            for P in parts(intro & Z):
                @lru_cache(None)
                def forest(X, length):
                    path = ancestors[X] if X else []
                    block = groups[X] if X else []
                    options = len(block) if length == len(path) else 0
                    best = {}
                    for t in range(options+1):
                        take = mask(block[:t])
                        boundary = A | P | mask(path[:length]) | take
                        cur = {(t,0):(0,take)}
                        for child in attached[X]:
                            row = tables[child].get(boundary & S[child], {})
                            cur = join(cur, {(0,h):entry for h,entry in row.items()})
                        for Y in roots[X]:
                            cur = join(cur, forest(Y,length+t))
                        for key,(value,witness) in cur.items():
                            put(best,key,value,witness)
                    return best
                row = join(forest(0,0),{(t,0):(0,mask(free[:t])) for t in range(len(free)+1)})
                for (g,h),(score,witness) in row.items():
                    m = g + P.bit_count()
                    put(table[A],m+h,score+choose2(m)+A.bit_count()*m,P|witness)
        tables[B] = table
    child = next(iter(T[root]))
    private = list(bits(root & ~child))
    for A,row in tables[child].items():
        for p in range(len(private)+1):
            m = A.bit_count()+p
            for h,(score,witness) in row.items():
                if m+h > omega:
                    put(answers,m+h,choose2(m)+score,witness|A|mask(private[:p]))
    return answers


def check(G,counters,flip=False):
    n = len(G)
    assert set(G)==set(range(n))
    result = solve_all(G,counters,flip)
    adj = [mask(G[v]) for v in range(n)]
    best = [0]*(n+1)
    values = [0]*(1<<n)
    for S in range(1,1<<n):
        i = S.bit_length()-1
        R = S ^ (1<<i)
        values[S] = values[R]+(adj[i]&R).bit_count()
        best[S.bit_count()] = max(best[S.bit_count()],values[S])
    for k, optimum in enumerate(best):
        val, selected = result[k]
        assert selected.bit_count()==k and val==values[selected]==optimum,(G.edges,k,result[k],optimum)
    counters['graphs']+=1
    counters['budgets']+=n+1
    counters['subsets']+=1<<n
    counters['k_above_clique_number']+=n-max((len(c) for c in nx.find_cliques(G)),default=0)


def generate(n,rng):
    G = nx.empty_graph(n)
    # Add a simplicial vertex by taking a random subset of an earlier bag.
    bags=[[]]
    for i in range(n):
        P = rng.choice(bags)
        Q = [v for v in P if rng.random()<0.79]
        G.add_edges_from((i,v) for v in Q)
        bags.append(Q+[i])
        if len(bags)>4 and rng.random()<0.67:
            bags.pop(0)
    labels = list(G)
    rng.shuffle(labels)
    return nx.relabel_nodes(G,dict(enumerate(labels)))


def main():
    atlas,random_cases = Counter(),Counter()
    for G in nx.graph_atlas_g():
        if not G or nx.is_chordal(G):
            check(G,atlas)
    rng=Random(20261221)
    for i in range(1500):
        G=generate(rng.randint(8,14),rng)
        check(G,random_cases,flip=bool(i%2))
    print(json.dumps(dict(networkx=nx.__version__,atlas_0_to_7=atlas,random_8_to_14=random_cases,
                          seed=20261221,status="PASS"),indent=2))


if __name__ == "__main__":
    main()
