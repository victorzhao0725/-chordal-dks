# Densest k-Subgraph on chordal graphs

[中文](README.zh-CN.md) · [Manuscript (PDF)](paper/main.pdf) · [LaTeX](paper/main.tex)

Zichun Zhao studies how to select exactly $k$ vertices inducing as many edges as possible. The draft gives a deterministic PTAS with running time $n^{O(1/\varepsilon)}$. It also gives an EPTAS for bounded VC dimension $d$ of the outside-neighborhood traces on maximal cliques. The exact algorithm covers $d\le 1$, and the decision problem is NP-complete at $d=2$.

The draft is under revision. Sections 4 and 6 need clarification on entry into short segments. In Section 8.3, equation (8.5) characterizes only the vertices of the child separator introduced at the current bag.

## Reproduction

Build with TeX Live and run the finite checks for the approximation and exact arguments with Python 3.13.

```sh
(cd paper && latexmk -pdf main.tex)
python3 -m pip install -r requirements.txt
for script in checks/check*.py; do python3 "$script" || exit 1; done
```
