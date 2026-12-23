# Two graph-theory counterexamples

Christopher Bryan

Two explicit finite graphs, with machine-readable edge lists and a dependency-free Python verifier. The results are stated as reproducible constructions, not claims of discovery priority or minimum possible size.

| Problem | Graph | Exact values |
| --- | --- | --- |
| Caro–Davila–Pepper’s TxGraffiti inequality | Connected cubic graph, 42 vertices | Independent domination number 14; minimum size of a maximal matching 13 |
| Davila’s Theo-Conjecture 22 | Connected claw-free graph, 9 vertices | Ordinary damage 2; zombie damage 9, exceeding 4 × 2 |

## Reproduce

Requires Python 3.10 or newer. No packages or network access are needed.

```sh
python3 verify.py
sha256sum -c SHA256SUMS
```

The verifier checks the precise graph data rather than assuming graph properties or comparing only stored numeric results.

### 42 vertices: independent domination versus matching

The 13 listed edges are a matching and leave an independent set of unmatched vertices, so the matching is maximal. Any maximal matching edge-dominates the graph. Each edge of a cubic graph covers at most five edges counting itself, so at least ceil(63/5) = 13 edges are needed. The 14 listed vertices are an independent dominating set. To rule out 13 or fewer, the verifier repeatedly selects an undominated vertex and branches over each legal choice in its closed neighborhood. Every dominating completion must select at least one such vertex. No branch succeeds within the budget.

Source conjecture: Yair Caro, Randy Davila, and Ryan Pepper, [New results relating independence and matchings](https://arxiv.org/abs/1909.09093), Conjecture 1 in the preprint and Conjecture 15 in the journal numbering.

### 9 vertices: zombie versus ordinary damage

The edge list encodes graph6 `H~CaG^A`. The verifier checks connectivity and the absence of an induced claw. It then computes a finite reachability game over states (pursuer, evader, damaged-vertex set). A state is winning for a target threshold if every legal pursuer move avoids capture and admits some evader response that reaches the target or an already winning state. Start with all states already at the target and iterate to a fixed point. States outside the fixed point can avoid the target indefinitely. Damage is added at the evader’s current vertex after a noncapturing pursuer move and an evader move; the evader may pass.

The evader can force ordinary damage of at least two from every initial pursuer choice. There are pursuer choices that prevent three. Under shortest-path pursuit, the evader can force damage to all nine vertices from every initial pursuer choice.

Source conjecture and rules: Randy Davila, [The Zombie Damage Number of a Graph](https://arxiv.org/html/2607.16382v1#S7), Conjecture 22.

These are computer-assisted results. The graph data, proof reasoning, and all verifier steps are visible here.

