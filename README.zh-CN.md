# 弦图最密 k 子图

**Zichun Zhao** · 研究草稿 · [English](README.md) · [论文 PDF](paper/main.pdf) · [LaTeX 源码](paper/main.tex)

给定简单无权弦图 $G=(V,E)$ 和预算 $k$，从 $n=|V|$ 个顶点中恰好选出 $k$ 个，使它们之间的边数最大。弦图中每个长度至少为四的环都有弦。记 $e(S)$ 为集合 $S$ 诱导的边数，$\\mathrm{OPT}=\\max_{|S|=k}e(S)$。

例如，一张三角形外接一个叶子的图，取 $k=3$ 时，选三角形得到 3 条边，选叶子及其邻点和另一个三角形顶点只得到 2 条边。算法要在给定预算内找到尽可能多的边。

## 论文的主要结果

令 $0<\\varepsilon<1$，$u=\\lceil 1/\\varepsilon\\rceil$。论文给出确定性算法，返回恰好 $k$ 个不同顶点，满足 $e(S)\\ge(1-1/u)\\mathrm{OPT}\\ge(1-\\varepsilon)\\mathrm{OPT}$。例如，要求损失至多 10% 时，取 $u=10$。

对于每个极大团 $L$，考察团外顶点在团内的邻域族 $\\{N(x)\\cap L:x\\notin L\\}$。令 $d$ 为这些集合族的最大 VC 维。它衡量团外顶点能在团内实现多少种不同的邻接模式。

| 范围 | 稿件中的结论 |
| --- | --- |
| 一般弦图，允许不连通 | PTAS，图部分的位运算时间为 $(n+2)^{O(u)}$ |
| $d$ 有界 | EPTAS，时间为 $2^{O((d+1)u\\log(2u))}(n+2)^{O(1)}$，覆盖树上路径的交图，包括区间图 |
| $d\\le 1$ | 多项式时间求出最优解 |
| $d=2$ | 判断最优边数是否达到给定阈值已是 NP 完全的 |

PTAS 指固定精度时运行时间为多项式。EPTAS 进一步要求多项式的次数与精度无关。上述时间界单独计算读取精度参数的成本。

### 算法思路

弦图的极大团可以组织成团树。相邻团的交集是分隔集。动态规划沿团树合并子问题，记录已选人数以及先前选择在分隔集上的限制。直接保存所有可能的子集会产生大量状态。

近似算法在每个极大团上贪心构造外邻域迹的覆盖网，用采样控制单个团上的损失，再通过不相交子问题间的交换控制总损失。算法只需要图、预算和精度，运行时无需给出 $d$ 或树模型。精确算法在 $d\\le1$ 时利用规范最优解中遗漏顶点的闭邻域包含链，以及团内的层叠集合族压缩状态。

### 星形团树的复杂度分界

设团树为星形，中心团为 $Q$。每个叶团与 $Q$ 的交集称为接触集。令 $a$ 限制每个接触集的大小，$c$ 限制每个中心顶点出现于多少个叶团。

- 若 $\\min(a,c)\\le1$ 或 $\\max(a,c)\\le2$，精确优化可在多项式时间内完成。
- 其余固定参数对的判定问题均为 NP 完全。两个最小困难情形 $(2,3)$ 和 $(3,2)$ 都有时间为 $2^{O(u)}(n+2)^{O(1)}$ 的确定性 EPTAS。除非 $P=NP$，否则这两类均无 FPTAS。

## 当前研究进度

公开稿的主线是一般弦图的线性精度指数、结构参数化的近似算法和精确复杂度分界。研究记录中的版本号表示内部研究阶段。

- **V9** 已得到一般弦图的 $(n+2)^{O(u)}$ 界。另有一条独立路线，在指定的 Word-RAM 模型下给出线性时间 $19/25$ 近似的计算机辅助证明，依赖数学归约和有限状态穷举。
- **V10–V11** 研究能否将一般弦图的时间降至 $f(u)(n+2)^{o(u)}$。部分密度和结构条件下已有改进。V11 将一般目标归约到一个常数倍区间内的子问题。记最优边数为 $o>0$，核心尺度为 $k^2/o=\\Theta(u)$。这个区间的统一求解器仍然缺失，一般情形的次线性指数仍是开放目标。
- **稿件修订** 第 4.3 和 6.2 节需要统一小段入口的承诺，保留一个可行集即可。第 8.3 节式 (8.5) 的适用范围是子分隔集里由当前袋新引入的顶点，继承自父分隔集的部分另行处理。

## Lean 已经证明了什么

本仓库发布论文和 Python 检查脚本。下述 Lean 4.16.0 源码位于独立研究目录，当前仓库的复现命令仅覆盖论文编译和有限实例检查。

**V4 的端到端定理。** 在 `ChordalPTAS_E2E_V4.lean` 中，`chordal_dks_ptas_v4_end_to_end` 对任意满足弦图条件的输入、$1\\le k\\le n$ 和有理精度 $p/q$（$0<p<q$），同时证明 `solveChordalPTASV4` 返回的集合 $S$ 满足三项性质。

1. $S$ 含有恰好 $k$ 个互异且合法的顶点。
2. $(q-p)\\mathrm{OPT}\\le q e(S)$。
3. 配套的 `solveChordalPTASV4Work` 计数至多为 $(n+2)^{\\texttt{ptasExponentV4}(p,q)}$。该版本的指数为 $O(u^4\\log(2u))$，计数单位由形式化的基本操作模型定义。

**V9 的局部引理。** `Path9.lean` 将路径上的逐步约束写成自然数不等式。`invariants` 证明任意步数下的累积不变量，`joint` 给出联合上界，`scalar` 证明一个齐次三次多项式不等式。图结构如何推出这些前提，以及有限状态穷举如何拼接成 $19/25$ 保证，仍依赖纸面证明和检查程序。

**下一步形式化。** 现稿的 $O(u)$ 指数、VC 维时间界、精确算法和困难性分界仍需各自的 Lean 证明。一个具体起点是形式化式 (8.5) 的分隔集分解，接着证明每次掩码投影和预算合并都能保留规范最优解。近似路线还需连接覆盖网大小、采样损失、全局交换和位复杂度，才能得到与现稿一致的端到端定理。

## 复现

在仓库根目录执行。编译使用 TeX Live、latexmk、pdfLaTeX 和 BibTeX。有限检查使用 Python 3.13 和 NetworkX 3.5。

```sh
(cd paper && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex)
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
for script in checks/check*.py; do python "$script" || exit 1; done
```

- [精确算法检查](checks/check_exact.py) 和 [独立复核](checks/check_exact_second.py) 在有限图上将动态规划与子集枚举对照。
- [接触度检查](checks/check_contact.py) 和 [独立复核](checks/check_contact_second.py) 检查小型连通三正则图上的归约及相关计数关系。

脚本中的断言失败会中断运行。通过检查说明所覆盖的实例符合预期。一般性结论的证明见论文。

## 引用

Zichun Zhao. *Approximation Schemes and an Exact Tractability Boundary for Densest k-Subgraph on Chordal Graphs*. Research manuscript. 引用时请附上所用版本的 [GitHub 提交链接](https://github.com/victorzhao0725/-chordal-dks/commits/main/)。
