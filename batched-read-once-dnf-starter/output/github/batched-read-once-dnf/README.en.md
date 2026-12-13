# Batched evaluation of stochastic read-once DNFs

[中文首页](README.md) · [Exact solver](demo.py) · [Verification](docs/verification.md) · [Sources](docs/references.md)

How much does it cost to wait for fewer rounds of feedback? Each term is an AND of independent fair bits. Terms share no variables. Their OR must be evaluated correctly on every input. Each batch is chosen using prior answers and paid for in full before any of its answers arrive. The round budget holds on every path.

For term widths `1 3 4`, query one bit each from the first and third terms. If the singleton is true, stop. Otherwise read the middle term and finish the third term only if its first bit was true. The optimum for two rounds is $2+3/2+3/4=17/4$. The sequential optimum is $345/128$.

![Branches of the optimal two-round policy and the exact cost curve](docs/example.svg)

~~~sh
python3 demo.py 1 3 4
python3 demo.py 1 3 4 --rounds 8 --table
python3 verify.py
python3 verify.py --lean
~~~

Python 3.10+ uses only the standard library. The last command additionally requires Lean 4.36.0. First-batch depths follow **sorted** widths. Use the default two-round solver for larger instances. Computing the whole table can be expensive.

## Results and proof guide

Write $G_r(n)$ for the worst ratio of the optimal expected cost in at most $r$ rounds to the optimal sequential cost on $n$ bits. Logs are base two. The full mathematical notes are in Chinese.

- [Round budget](docs/rounds.md). The optimal round budget for any fixed approximation factor greater than one is $\Theta(\log n\log^*n)$. For $2\le B\le n$ the order is $(1+\log^*n-\log^*B)\log n/\log B$. The leading constant is one when both $B$ and the iterated-log difference diverge.
- [Few rounds](docs/cost.md). Put $L=\lceil\log n\rceil$, $a=\log(n/L)/r$ and $K=2^a$. For $r\ge2$ and $K\ge C_0L$ with a sufficiently large absolute constant $C_0$, the worst ratio is $\Theta(LK/\min\{r,a\})$. In particular two rounds give $\Theta(\sqrt{n\log n})$.
- [Near sequential evaluation](docs/deadline.md). Losing one round increases the optimum by exactly $2^{1-n}$ on every formula with $n\ge2$. For $1\le k=o(\sqrt n)$, the worst relative excess is $G_{n-k}(n)-1\sim n^{k-1}/(2^n(k-1)!)$.
- [Exact algorithms](docs/algorithms.md). An exchange argument orders surviving widths. Two rounds admit a polynomial-time sweep. Partition dynamic programming takes $2^{O(\sqrt n)}$ time, with a refinement to $2^{O(\sqrt k)}\operatorname{poly}(n)$ for $k=n-r$ missing rounds.

These are mathematical derivations awaiting independent review. The [finite checks](checks/verification.txt) and [Lean axiom reports](checks/axioms.txt) cover selected steps. Open questions include polynomial-time exact three-round optimization and sharp costs between the regimes above. OpenAI Codex assisted with derivations, literature review, code, and verification.
