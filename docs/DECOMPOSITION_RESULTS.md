# Retrieval vs reranking decomposition — CORRECTED

MEASURED 2026-12-01, corrected same day after verifying candidate
construction. **The first version of this document claimed "retrieval is
solved, 0 failures in 4200 episodes." That claim was a tautology and is
withdrawn.** See "Correction" below.

## Correction: why the first headline was vacuous

`scripts/eval_stacked.py:40 build_rows` iterates `for m in machines` and
emits one row per machine per episode. Verified on the artifact:

| Check | Value |
|---|---|
| episodes | 4200 |
| candidate-count distribution | **26 for all 4200** |
| positives per episode | exactly 1 |

Every episode's candidate set is the full 26-machine roster. "Retrieval
failure = 0" is therefore true *by construction*, not a measurement of
the pipeline. The DecompRCA split does not apply to a dense candidate set.

## What the stage-2 artifact actually measures

A 26-way ranking task: given all machines, put the true root first.

| Outcome | n | share |
|---|---|---|
| Top-1 correct | 1923 | **0.458** |
| Not top-1 | 2277 | 0.542 |

Random baseline is 1/26 = 0.038. The ranker is ~12x random and wrong more
often than right.

### Per family (stage-2, 26-way)

| Family | n | top-1 acc |
|---|---|---|
| breakdown | 600 | **0.865** |
| bias | 600 | 0.588 |
| spike | 600 | 0.577 |
| drift | 600 | 0.567 |
| delay | 600 | 0.320 |
| quality | 600 | 0.153 |
| loss | 600 | **0.135** |

The weak families are a *ranking* failure over a complete candidate set —
not evidence absence, and not retrieval.

## The arm where retrieval IS a real bottleneck

`artifacts/dataset_v6.parquet` (100 single-root faulted episodes),
possibility layer (`neighborhood` → `rank_nodes` → `upstream_paths`),
`scripts/eval_decomposition.py`:

| Arm | candidates/ep | root retrieved | top-1 acc |
|---|---|---|---|
| radius-2 (production window) | 7.0 | **0.29** | 0.06 |
| full reach | 26.0 | **1.00** | 0.06 |

Here retrieval is genuinely lossy: the radius-2 window contains the true
root only 29% of the time. Widening to full reach fixes retrieval
(0.29 → 1.00) and leaves accuracy unchanged (0.06 → 0.06), because
ranking is weaker still.

## Corrected findings

1. **Ranking is the bottleneck at both layers** — 0.458 over all 26
   machines (stage-2), 0.06 over the windowed possibility layer.
2. **Widening the evidence window is still dead as a fix** — measured
   0.06 → 0.06 with 3.7x candidates. This finding survives the correction.
3. **The stage-2 "retrieval solved" claim is withdrawn.** It tested
   nothing. Any paper text must not cite it.
4. **Weak families remain the target**: loss 0.135, quality 0.153, delay
   0.320 against breakdown 0.865.

## Verification of the 0.458 figure (PASSED)

| Check | Result |
|---|---|
| `sha256sum artifacts/stage2-oof.npz` | `0ce964a6…bdf8bf` — **matches** `ranker-calibration.json` lineage `stage2_oof_sha256` |
| Independent reimplementation (loop, no vectorised trick) | 1923/4200 = **0.4579** — identical |
| `ranker-calibration.json` `eval_pooled.forced_top1` | **0.4548** (n=2100, eval half) |
| `risk_coverage_eval` @ coverage 1.0 | risk 0.5452 → accuracy **0.4548** ✓ internally consistent |
| Full OOF vs eval half | 0.4579 vs 0.4548 ✓ same distribution |

**Verdict: the artifact is the lineage-pinned one and 0.458 is trustworthy.**
Pooled MRR is 0.1522.

### Why 0.458 differs from the documented 0.432–0.436

Those are **different pipelines**, not a contradiction:

| Number | What it measures | n |
|---|---|---|
| 0.432–0.436 | end-to-end, frozen sentinel + stage-2 (**fired episodes only**) | 4200 pooled |
| 0.4548 | stage-2 OOF, eval half | 2100 |
| 0.4579 | stage-2 OOF, full | 4200 |

Sentinel gating changes which episodes enter, hence the ~2pp gap. Cite the
stage-2 number as "stage-2 OOF top-1 = 0.458 (full) / 0.455 (eval half)",
never as end-to-end.

### Not possible here

A clean regeneration (`PYTHONPATH=. python3 scripts/eval_stacked.py`) cannot
run in this checkout: `artifacts/oof_identity.parquet`,
`artifacts/frozen_oof.parquet`, and `artifacts/onsets.parquet` are absent.
Verification is therefore artifact-level (hash + arithmetic + internal
consistency), not end-to-end reproduction.

## Lesson recorded

The interesting-looking number (0 retrieval failures) was the one to
distrust. A perfect score on a derived artifact usually means the artifact
was built to guarantee it. Check candidate construction before quoting a
decomposition.
