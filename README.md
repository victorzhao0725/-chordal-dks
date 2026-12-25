# Densest k-Subgraph on Chordal Graphs

**Zichun Zhao** · Research manuscript · [中文说明](README.zh-CN.md) · [Paper (PDF)](paper/main.pdf) · [LaTeX source](paper/main.tex)

Given a simple unweighted chordal graph $G=(V,E)$ and a budget $k$, choose exactly $k$ of its $n$ vertices to maximize the number of edges among them. Every cycle of length at least four in a chordal graph has a chord. Write $e(S)$ for the number of edges induced by $S$ and $\\mathrm{OPT}=\\max_{|S|=k}e(S)$.

For example, attach a leaf to a triangle and set $k=3$. Choosing the triangle gives three edges. Choosing the leaf, its neighbor and another triangle vertex gives two.

## Results in the manuscript

For $0<\\varepsilon<1$, set $u=\\lceil 1/\\varepsilon\\rceil$. The deterministic algorithm returns exactly $k$ distinct vertices with
$e(S)\\ge(1-1/u)\\mathrm{OPT}\\ge(1-\\varepsilon)\\mathrm{OPT}$.
For a loss of at most 10%, take $u=10$.

For each maximal clique $L$, consider the family of traces $\\{N(x)\\cap L:x\\notin L\\}$. Let $d$ be the maximum VC dimension of these families. A subset of $L$ is shattered if the outside vertices realize every possible neighborhood on that subset.

| Graph class | Result |
| --- | --- |
| All chordal graphs, including disconnected graphs | PTAS in $(n+2)^{O(u)}$ bit operations |
| Bounded $d$ | EPTAS in $2^{O((d+1)u\\log(2u))}(n+2)^{O(1)}$ time, including intersection graphs of paths in a tree and interval graphs |
| $d\\le 1$ | Polynomial-time exact optimization |
| $d=2$ | Deciding whether the optimum reaches a given threshold is NP-complete |

A PTAS runs in polynomial time for every fixed precision. An EPTAS keeps the polynomial degree independent of precision. The bounds above count graph operations separately from the cost of reading the precision.

### How the algorithms work

A clique tree organizes the maximal cliques. The intersection of two adjacent cliques is a separator. The dynamic program combines subproblems by tracking the budget and the restriction of earlier choices to each separator. Storing every possible subset of a separator can require exponentially many states.

The approximation algorithm greedily builds a covering net of external traces at each clique. Sampling bounds the loss at one clique. Exchanges between disjoint subproblems control the total loss. The algorithm takes only the graph, budget and precision and constructs the net without knowing $d$ or a tree representation.

For $d\\le1$, the exact algorithm uses chains of omitted vertices ordered by closed-neighborhood inclusion in a canonical optimum. A laminar family within each clique lets the algorithm combine these choices efficiently.

### Star clique trees

Suppose a clique tree is a star with center $Q$. Each leaf clique intersects $Q$ in its contact set. Let $a$ bound the size of a contact set and $c$ bound the number of leaf cliques containing any one center vertex.

- Exact optimization takes polynomial time if $\\min(a,c)\\le1$ or $\\max(a,c)\\le2$.
- For every other fixed pair the decision problem is NP-complete. Both minimal hard pairs $(2,3)$ and $(3,2)$ admit a deterministic EPTAS in $2^{O(u)}(n+2)^{O(1)}$ time. Neither admits an FPTAS unless $P=NP$.

## Research status

The version numbers below identify stages of the research. The public manuscript focuses on the linear dependence of the exponent on $u$, structural approximation schemes and exact complexity boundaries.

- **V9** established the $(n+2)^{O(u)}$ bound for general chordal graphs. A separate computer-assisted argument gives a linear-time $19/25$ approximation in a specified word-RAM model. It relies on mathematical reductions and exhaustive checks of finite state spaces.
- **V10–V11** investigate whether general chordal graphs admit an algorithm running in $f(u)(n+2)^{o(u)}$ time. Some density and structural assumptions allow improvements. V11 reduces the general question to a constant-factor window. Writing $o>0$ for the optimal edge count, the critical scale is $k^2/o=\\Theta(u)$. A uniform solver for this window remains open.
- **Manuscript revisions** Sections 4.3 and 6.2 need a consistent statement that entry into a short segment preserves a feasible set. In Section 8.3, equation (8.5) describes the part of the child separator introduced at the current bag. The inherited part requires separate treatment.

## What Lean proves

The Lean 4.16.0 sources discussed here live in a separate research workspace. This repository contains the manuscript and Python checks. The commands below reproduce those checks and the paper build.

**V4 end-to-end theorem.** In `ChordalPTAS_E2E_V4.lean`, the theorem `chordal_dks_ptas_v4_end_to_end` applies to every chordal input with $1\\le k\\le n$ and rational precision $p/q$ satisfying $0<p<q$. It proves three properties of the output $S$ of `solveChordalPTASV4`.

1. The output contains exactly $k$ distinct valid vertices.
2. The edge count satisfies $(q-p)\\mathrm{OPT}\\le q e(S)$.
3. The companion function `solveChordalPTASV4Work` counts at most $(n+2)^{\\texttt{ptasExponentV4}(p,q)}$ steps. The exponent for this version is $O(u^4\\log(2u))$. The formal model defines the primitive operations being counted.

**V9 arithmetic lemmas.** In `Path9.lean`, `invariants` proves cumulative identities and inequalities for arbitrary walk lengths, `joint` gives a combined bound, and `scalar` proves a homogeneous cubic inequality over natural numbers. The graph arguments establishing the hypotheses and the finite checks needed for the full $19/25$ guarantee remain part of the computer-assisted proof.

**Next formalization steps.** The manuscript's $O(u)$ exponent, VC-dimension bound, exact algorithm and hardness results still need Lean proofs. A concrete starting point is the separator decomposition in equation (8.5), followed by the preservation of a canonical optimum under mask projection and budget convolution. For the approximation theorem, an end-to-end proof must connect net size, sampling loss, global exchanges and bit complexity.

## Reproduction

Run these commands from the repository root. The paper build uses TeX Live with latexmk, pdfLaTeX and BibTeX. The finite checks use Python 3.13 and NetworkX 3.5.

```sh
(cd paper && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex)
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
for script in checks/check*.py; do python "$script" || exit 1; done
```

- The [exact DP check](checks/check_exact.py) and [independent check](checks/check_exact_second.py) compare dynamic programming with subset enumeration on finite graphs.
- The [contact-degree check](checks/check_contact.py) and [independent check](checks/check_contact_second.py) test the reductions and counting identities on small connected cubic graphs.

A failed assertion stops the run. Passing these tests establishes agreement on the instances checked. See the manuscript for the general proofs.

## Citation

Zichun Zhao. *Approximation Schemes and an Exact Tractability Boundary for Densest k-Subgraph on Chordal Graphs*. Research manuscript. Please include the [commit permalink](https://github.com/victorzhao0725/-chordal-dks/commits/main/) for the version you used.
