"""Causal propagation features for the stage-2 ranker.

Motivation: the ranker's pooled top-1 sits near 0.46 — loss and quality
rank near 0.14 while breakdown clears 0.86 — and its feature set carries
26 one-hot machine identity columns plus per-machine vote/onset
aggregates. Those say *how loud* a machine is, not whether it *causes*
the others. These features add the missing direction.

All features are computed per (episode, machine) candidate from the
episode frame plus that episode's onsets and the twin DAG. Pure functions,
no I/O, so they are unit-testable without the battery.
"""

from __future__ import annotations

from collections import defaultdict, deque


def _reverse(edges: dict[str, list[str]]) -> dict[str, list[str]]:
    rev: dict[str, list[str]] = defaultdict(list)
    for u, vs in edges.items():
        for v in vs:
            rev[v].append(u)
    return dict(rev)


def _bfs(src: str, edges: dict[str, list[str]], max_depth: int) -> dict[str, int]:
    """Forward hop distance from src (downstream direction)."""
    dist = {src: 0}
    q = deque([(src, 0)])
    while q:
        u, d = q.popleft()
        if d >= max_depth:
            continue
        for v in edges.get(u, []):
            if v not in dist:
                dist[v] = d + 1
                q.append((v, d + 1))
    return dist


def causal_features(
    machines: list[str],
    edges: dict[str, list[str]],
    onsets: dict[str, int],
    own_state: dict[str, str],
    max_depth: int = 4,
) -> dict[str, tuple[float, ...]]:
    """Per-machine causal features.

    Args:
        machines: full roster (candidate order).
        edges: twin DAG, upstream -> downstream.
        onsets: affected machine -> onset step (absent = unaffected).
        own_state: machine -> state at onset ('DOWN'/'STARVED'/'RUN'/...).

    Returns: machine -> 7-tuple
        0 up_norm        affected upstream count / n_affected
        1 down_norm      affected downstream count / n_affected
        2 up_hop_w       sum 1/hop over affected upstream
        3 down_hop_w     sum 1/hop over affected downstream
        4 precedence     fraction of affected downstream with onset >= own
        5 down_up_ratio  down_norm / (up_norm + eps)  — root shape
        6 isolated       1.0 when neither side has affected neighbours
    """
    rev = _reverse(edges)
    affected = {m for m in machines if m in onsets}
    n_aff = max(1, len(affected))
    out: dict[str, tuple[float, ...]] = {}
    eps = 1e-6

    for m in machines:
        if m not in affected:
            out[m] = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0)
            continue
        fwd = _bfs(m, edges, max_depth)
        bwd = _bfs(m, rev, max_depth)

        ups = [u for u in affected if u != m and u in bwd]
        downs = [d for d in affected if d != m and d in fwd and d not in bwd]

        up_norm = len(ups) / n_aff
        down_norm = len(downs) / n_aff
        up_hop = sum(1.0 / max(1, bwd[u]) for u in ups)
        down_hop = sum(1.0 / max(1, fwd[d]) for d in downs)

        if downs:
            t0 = onsets[m]
            precede = sum(1 for d in downs if onsets[d] >= t0) / len(downs)
        else:
            precede = 0.0

        # Clipped: tree models are monotone-invariant but raw 1e6 values
        # destabilise the per-fold normalization used downstream.
        ratio = min(down_norm / (up_norm + eps), 10.0)
        isolated = 1.0 if not ups and not downs else 0.0
        out[m] = (
            float(up_norm), float(down_norm), float(up_hop), float(down_hop),
            float(precede), float(ratio), float(isolated),
        )
    return out
