# Reproduction guide · 复算说明

[中文介绍](../README.md) · [English overview](../README.en.md)

## Numerical checks · 数值核验

Run at the repository root with Python 3.10 or later. No third-party package or network access is needed for this step.

在仓库根目录执行以下命令。数值部分只依赖 Python 3.10 或更高版本的标准库，无须联网。

```bash
python verification/check.py
```

The driver copies the programs into a temporary directory, runs them in the order below, and compares both tables against the committed CSV files. It exits with an error on any disagreement. The expected last line begins with `PASS`.

检查程序在临时目录内依次运行以下脚本，并与仓库内两份 CSV 比较。若有差异会以错误退出，全部通过时最后一行以 `PASS` 开头。

| Script / 脚本 | Check / 内容 |
|---|---|
| [stress.py](stress.py) | Direct counts over 36 small periods, 2,146,304 finite subset patterns, and 175,575 tests of the number of choices within a level. 逐周期、逐模式及同层组合检查。 |
| [window.py](window.py) | Generates [previous.csv](previous.csv) using a moving window of totient levels. Also checks 19 bins by exact inclusion–exclusion through length 28. 重建移动窗口表，并用直接容斥核验长度截断模型。 |
| [audit.py](audit.py) | Generates [global.csv](global.csv) from a fixed cutoff of 200 in the totient value. Checks all 130 inclusions before rounding. 按欧拉函数值 200 截断并核对全部 130 个区间。 |

Both tables concern base 10 and $D=210$. The rows cover $33\le n\le162$. The lower and upper columns enclose $Q_n=B_n\rho_n$. In `global.csv`, `t` is the last totient level and `nested_before_rounding` is 1 when the internal rational enclosure lies within the stored window bounds. Decimal endpoints are rounded outwards. Finite checks supplement the proofs.

两份表格都取十进制、$D=210$。每行给出 $Q_n=B_n\rho_n$ 的下界与上界。`t` 是最后一个欧拉函数值层。`nested_before_rounding` 为 1 表示全局算法在最终十进制舍入前得到的有理数区间，包含于已保存的移动窗口区间中。两种方法的端点均向外舍入。图中仅用浮点数绘制区间中点。

### Window bound · 移动窗口界

For comparison with Section 8, the older calculation sets $\ell=\lfloor 2t/3\rfloor$ and $u=2\ell+1$. It fixes all levels through $\ell$, allows choices inside $(\ell,u]$, and excludes higher levels. Inside the window the only dependencies are pairs $(j,2j)$ with $j$ odd, since two distinct comparable levels differ by a factor of at least 2.

Let $P$ be the product from Section 7 restricted to the window. Write $k'$ for the number selected inside, $B'$ for their minimum cost and $z=10^t$. Set $A=B'[x^{k'}]P(x)$ and $U=B'z^{-k'}P(z)$. With $\alpha=8/35$, the bounds are

$$
\alpha A(1-T)\le Q_n\le \alpha\left(A+U\frac{\delta}{1-\delta}\right),
$$

$$
T=8(\ell+1)^2 10^{-\ell-1},\qquad
\delta=5\ell^2 10^{\ell-t}+8(u+1)^2 10^{t-u-1}<1.
$$

The bound $r_s\le 2s^2$ and equation (3) control the omitted boundary mass by $T$. Dropping order constraints outside the window, a missing lower index costs $w_j/z$ and an extra upper index costs $z/w_j$. Their sum is at most $\delta$. All nonempty combinations have weight at most $e^\delta-1\le\delta/(1-\delta)$. The check also shifts $\ell$ down by one and recomputes $u$.

移动窗口算法固定低层全选、高层不选，只在中间层计算生成函数。下界扣除边界损失 $T$。上界按遗漏低层或增加高层所需的权重控制总误差。程序还把窗口左端点下移 1 后重新计算，两次区间须相交。全局算法则直接使用论文式 (14)。

## Building the PDFs · 编译论文

The [three PDFs](../paper/) are ready to read. The source includes the vector plot. Rebuilding the individual PDFs requires XeLaTeX, STIX Two and Fandol. TeX Live 2025 was used. Run each entry point twice to resolve references.

[三份 PDF](../paper/) 可直接阅读。源码内含矢量图。用 XeLaTeX 和 STIX Two、Fandol 字体编译每个版本两次，以解析交叉引用。

```bash
cd src
xelatex -no-shell-escape -halt-on-error Repunit-EN.tex
xelatex -no-shell-escape -halt-on-error Repunit-EN.tex
xelatex -no-shell-escape -halt-on-error Repunit-ZH.tex
xelatex -no-shell-escape -halt-on-error Repunit-ZH.tex
python parallel.py
```

The last command combines the two PDFs and preserves links. The combined output and both individual rebuilds stay in `src/`. The optional tools [parallel.py](../src/parallel.py) and [plot.py](plot.py) use PyMuPDF and ReportLab. To regenerate the vector plot and the README image, run the following from the repository root before compiling.

最后一条命令合成对照版并保留链接。编译结果位于 `src/`。合版和重绘图表需要 PyMuPDF 与 ReportLab。若要重绘论文用图和首页预览图，在编译前从仓库根目录执行下面两条命令。

```bash
python -m pip install -r verification/requirements-figures.txt
python verification/plot.py
```
