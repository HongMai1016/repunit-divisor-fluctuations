# Density fluctuations for integers with a prescribed number of repunit divisors

[English paper](paper/Repunit-EN.pdf) · [中文论文](paper/Repunit-ZH.pdf) · [Parallel edition](paper/Repunit-Parallel.pdf) · [中文介绍](README.md) · [Reproduce the calculations](verification/README.md)

**How common are integers with exactly $n$ repunit divisors? How much can the smallest example tell us about their frequency?**

In base ten, the positive divisors of $1111$ are $1,11,101,1111$. Exactly three of them consist entirely of ones. The paper studies the distribution of this count for every fixed base.

## Comparing frequency with the reciprocal minimum

Fix a base $b\ge2$ and an integer $D\ge1$. Write $R_j=(b^j-1)/(b-1)$ for the repunit of length $j$, including $R_1=1$. Among positive integers coprime to $D$, take those divisible by exactly $n$ distinct repunits. Let $B_n$ be their least member and $\rho_n$ their natural density **among all positive integers**. The choice $D=1$ removes the coprimality restriction.

Multiples of $B_n$ have density $1/B_n$. Theorem 1 compares $\rho_n$ with that benchmark through $Q_n=B_n\rho_n$.

- The lower limit of $Q_n$ is $\varphi(D)/D$, where $\varphi$ is Euler's totient.
- For every fixed $C>0$, the proportion of indices $n\le X$ with $Q_n>n^C$ tends to one as $X$ grows.

The ratio can be large even though the density $\rho_n$ itself tends to zero.

## Two positions in the same totient level

![Scaled densities for indices 33 through 162 in the decimal example. Index 135 gives about 9.618 and index 139 gives about 0.229.](figures/density.png)

Here $b=10$ and $D=210$. The horizontal line is $8/35$. The dots are midpoints of the [computed enclosures](verification/global.csv).

Why does $Q_{135}\approx9.61808$ while $Q_{139}\approx0.228573$? Group eligible lengths by their totient. Both indices reach the same group of nine lengths. At the first index only five are needed, leaving several choices close to the minimum. At the second, all nine must be selected in the minimizing pattern. This explains the contrast in the plot. Sections 4–6 prove the asymptotic statements.

## Reading and reproducing the paper

- Sections 2–4 derive the density of each divisor pattern, the asymptotic minimum and the lower limit.
- Sections 5–6 compare the ratio with totient multiplicities and justify applying [Luca and Pollack's theorem](https://doi.org/10.5802/jtnb.783) after reordering.
- Sections 7–8 give a generating function approximation and explicit bounds for finite calculations.

Run this command at the repository root with Python 3.10 or later. The numerical checks use only the standard library and rebuild both tables in a temporary directory.

```bash
python verification/check.py
```

[Build instructions](verification/README.md) · [LaTeX source](src/article.tex) · [Global calculation](verification/audit.py) · [Moving window](verification/window.py)

## Background and status

The starting point was [OEIS A335038](https://oeis.org/A335038). A [Lean proof submitted by xor2k](https://github.com/lefttosolve2/open-math-agents/pull/57428) already gives the decimal existence construction. This manuscript studies the frequency of repunit divisor counts. The case $b=10,D=1$ concerns [A083230](https://oeis.org/A083230) and [A340549](https://oeis.org/A340549). For $D=210$ the count agrees with that of Zuckerman divisors on the integers coprime to 210. The resulting minimum gives only an upper bound for the unrestricted minimum in A335038.

This is an AI-assisted research manuscript. OpenAI Codex was used for the mathematics, code, writing and translation. The manuscript has not been submitted to a journal, externally peer-reviewed or formally verified in full. No claim of priority is made. Corrections, counterexamples and references to related work are welcome.
