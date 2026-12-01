# Verdandi — Reproduction & Code Audit

Auditor: subagent (read-only). Date: 2026-12-01.
Target: `paper/probes-2026-12-01` @ `bb36e5d` ("paper: second-configuration replication + delay timing baseline"), worktrees `/tmp/opencode/verdandi-seed2` (`paper/seed2` @ `40759fd`) and `/tmp/opencode/verdandi-delayB` (`paper/delayB` @ `d92990c`).
Cited artefact: `commit 1d6ade5`, `https://github.com/BlackPool25/Verdandi` (`paper/sections/testbed.tex:114`).

Verdict: the manuscript's numbers are internally consistent and mostly traceable to committed JSON. The **release mechanics are broken**: the cited commit contains no paper, the second configuration is not reproducible from the cited repository, the manifest is stale, and four claim groups have no committed script.

---

## 1. Findings

| Area | Finding | Severity | Evidence |
|---|---|---|---|
| Commit citation | The footnote cites `1d6ade5`, which contains **zero** paper files. It is `origin/main`'s tip and only adds `docs/PAPER_POSITIONING.md`, `docs/REPRODUCE.md`, `README.md`. The paper, probes, figures, and generator patch live two commits later on an **unpushed local branch**. | **Critical** | `git show --stat 1d6ade5` = 3 files, all `docs/`+`README`; `git ls-tree -r 1d6ade5 \| grep -c '^paper/'` → `0`; `git branch -r --contains bb36e5d` → empty |
| Commit citation | Correct citable object is `bb36e5d` (branch HEAD, contains `paper/`, `paper_workspace/probes/*`, `paper_workspace/experiments/*`), or a tag on it. `paper/artifact/README.md` already tells authors to tag `paper-v1.0.0`, but **no such tag exists** (`git tag -l` → `window-gbm-v1`, `window-gbm-v2` only). | **Critical** | `git tag -l`; `git ls-tree -r HEAD --name-only \| grep probes` (25 probe files present at HEAD) |
| Second configuration | "A second configuration and draw (seed 1)" is not reproducible from the cited repo. The `--variant` flag lives only in `paper/seed2` (`40759fd`, 2 added lines in `scripts/gen_mass_battery.py`), which is **unpushed**; the seed-2 battery, `oof_identity.parquet`, `onsets.parquet` and `metadata.json` live only as git-ignored files in `/tmp/opencode/verdandi-seed2` (1.05 GB). | **Critical** | `git branch -vv` (no upstream); `git log origin/paper/seed2` → unknown revision; `git status --short --ignored` in worktree shows all `artifacts/*.parquet` as `!!` |
| Second configuration | `paper_workspace/probes/seed2_summary.py:9` hardcodes `SRC = pathlib.Path("/tmp/opencode/verdandi-seed2")` and **copies** JSONs (`shutil.copy`) rather than computing them. The script is machine-specific and cannot run anywhere else. | **High** | `seed2_summary.py:9,20-30` |
| Second configuration | Provenance of the variant is not in the data: shards carry only `code_version` (`twin-2.5.0-topology-A`); `variant_id: rebalanced-funnel-seeded` appears only in the untracked `artifacts/metadata.json`. A reader regenerating with the default variant gets a different plant with no way to notice. | **High** | parquet schema columns; `artifacts/metadata.json:12`; `artifacts/gen.log` = `mass m0b-mass-balanced-v1` |
| Second configuration | Mitigating: `src/twin.py:1975` already accepts `variant=` on `main`, and `src/config.py:488` already defines `rebalanced-funnel-seeded`. Only the CLI flag is missing, so the gap is 2 lines + a documented command — cheap to close. | Info | `git show 40759fd`; `src/config.py:451-495` |
| §IV-C / Table I | All 7 trivial baselines, the 0.4595/0.4579 pair, the 0.092 gap, the 0.000/+0.0016/+0.0014 ablation deltas, and the 0.5607/0.6638/0.6952/0.2043/0.1012 chain **match** their JSONs exactly. | OK | `paper_workspace/experiments/deep_checks.json`; `headline_verification.json`; `artifacts/causal-ablation.json`; `artifacts/signal-ablation.json`; `artifacts/station-ablation.json`; `artifacts/leakage-robustness.json` |
| §IV-C separability | All Table II AUCs, "most dev." rates and the raw-window values (0.497/0.484, 1.000, 0.73–0.76, 0.982) match. Two blemishes: delay AUC is **0.9808** in JSON but printed **0.981** (fine), while the raw-window *control* families were run at **60 bins, not 180** — the sentence "180 ticks by eight channels per machine" is true only for loss/quality. | Low | `separability.json`; `raw_window.json`; `raw_window_probe.py:40` (`bins = 180 if fam in FULL else 60`) |
| §IV-D / Table II | Delay 0.323/0.352/0.335/0.433, 0.875 (180 bins) / 0.865 (60 bins), 0.045 change-point, 0.981 AUC, "median rank 13th", "6%" — **all match**. Delay numbers are the paper's strongest chain. | OK | `delay_model.json`; `timing_baseline.json`; `deep_checks.json` |
| §IV-E severity | The severity paragraph has **no committed script or JSON**. `verify_headline.py:severity()` produces **0.6319 / 0.2838** on the 0.4579 arm; the paper prints **0.631 / 0.288**, which the internal ledger says belongs to the 0.4595 arm — but no script emits it. The per-family rungs (`1.000/1.000/0.960/0.863`, `0.157/0.177/0.163`, `0.153/0.123`, `0.140/0.140`, `0.303/0.343`) appear **nowhere** in `artifacts/` or `paper_workspace/experiments/`. | **High** | `headline_verification.json` severity block; `paper_workspace/audit_numbers.md:171,253`; `grep -r '0.153\|0.343' artifacts/*.json` → nothing |
| §V-C selective | 0.611 coverage / 0.697 accuracy / 0.303 risk reproduce. The other end of the stated range, **0.702 / 0.298**, exists only in `docs/` + `02_claims_ledger.csv`, not in any artifact. The paper discloses it is a range across arms, so this is a sourcing gap, not an error. | Medium | `headline_verification.json:gate_sensor_only`; `paper_workspace/audit_numbers.md:147` |
| Abstract | "End-to-end, including detection, scores 0.432–0.436" has **no committed artifact**; the claims ledger marks it `no committed artifact`. It is an abstract-level claim. | **High** | `02_claims_ledger.csv` CL40; `artifacts/e2e-selective-n200-s*.json` only support the withdrawn 0.015/0.025 coverage points |
| §VII threats | The SWaT external check (35/35 segments, pointwise F1 0.113, P 0.060 / R 0.999, clean-fire 1.000) has **no committed script or data**. Evidence lives only in `/tmp/sota-benchmark/` (`run_sota.py`, `SOTA_REPORT.md`, `swat_labels.parquet`), outside the repo and outside the manifest. | **High** | `grep -rn sota-benchmark` → only `frontend/src/data/system-metrics.json` lineage text says "not in repo"; `ls /tmp/sota-benchmark` |
| §VII threats | "The twin accepts multi-root specs (we verified two origins)" is **not reproducible**: `multiroot_check.py` prints `root_id: null, root_ids: null` for all three seeds, because `run_episode` no longer returns those keys. The ledger claims `root_ids ['A0','B2']`. The script has no assertion, so it rotted silently. | **High** | Ran it: `PYTHONPATH=. python3 paper_workspace/probes/multiroot_check.py` → three `null`s; `run_episode` record keys contain no `root*` field |
| Table I / intro counts | Intro and contribution 1 say "five trivial baselines and six ablation arms". Table I lists **six** baselines (random, family prior, last alarm, topology, down-time, deviation), and `causal-ablation.json` + `signal-ablation.json` contain **five** non-baseline arms (B,C,D,E,F) with A repeated as the baseline in both files. | Low | `introduction.tex:83,100-101`; `tab:baselines` rows; the two ablation JSONs |
| Reproducibility (ran) | `timing_baseline.py` and `graph_baseline.py` reproduce their committed JSONs **byte-identically** (`git diff` clean after re-run). 0.045 and 0.077 confirmed. | OK | re-run; `git status --short paper_workspace/probes` → empty |
| Reproducibility (not run) | `raw_window_probe.py`, `delay_model.py` and `separability_probe.py` would overwrite committed JSON, so not re-run. Their logs (`raw_window.log`, `separability.log`) are committed and consistent with the JSONs. | Info | — |
| Path assumptions | All probes assume CWD = repo root (`artifacts/m0b_mass_*.parquet`, `paper_workspace/probes/`) and `delay_model.py` does `sys.path.insert(0, "paper_workspace/probes")`. Undocumented; `paper/README.md` never mentions `paper_workspace/probes/` at all, so the probe suite that backs §IV-C/D is undiscoverable. | Medium | `grep -n 'OUT = pathlib.Path' probes/*.py`; `paper/README.md` |
| Probe quality — leakage | Clean. `raw_window_probe` never reads `fault_mask`, never uses a clean prefix, z-scores **inside** the 120–300 window (verified: no `fault_mask`/`pre` in `load_family`), so it does **not** use the injected interval. `separability_probe` does use the injected interval and says so. Folds are `GroupKFold` on episode in both, labels are the root, no window from an eval episode can enter training. | OK | `raw_window_probe.py:47-84`; `separability_probe.py:104-118` |
| Probe quality — seeds | All randomness is pinned: `random_state=0`, `default_rng(0)`, `GroupKFold` (deterministic), `_lambdarank_cv(..., 0)`. No unseeded draws except `family_prior`'s permutation, which is `default_rng(0)`. | OK | `baselines_and_ci.py:70`; `topo_misattrib.py:100` |
| Probe quality — timing baseline | Fair as a *simple* detector (no interval, no prefix, 180-tick window, per-channel sd), but it is a single univariate change point per machine per channel, argmax over channels. Comparing 0.045 against a 480-feature GBM to conclude "not a single-channel step" risks a straw-man reading; the text hedges ("simple change-point detector") but a multivariate timing baseline is absent. | Medium | `timing_baseline.py:44-64` |
| Probe quality — delay model | Not a deployable window model in the strict sense: the 180-tick window boundary is the episode definition (tick 120), i.e. it assumes the incident window is known. That is weaker than an oracle *fault interval*, so the "0.875" is defensible, but the paper should say the window is assumed known. | Medium | `raw_window_probe.py:70-72`; `regimes.tex` delay paragraph |
| Artefact manifest | `MANIFEST.sha256` is **stale**: 7 of 22 entries fail (`main.pdf`, `abstract.tex`, `conclusion.tex`, `regimes.tex`, `related.tex`, `threats.tex`, `traceability.tex`) because the `.tex` was edited at 17:55, after the manifest was written at 17:04. | **Critical** | `sha256sum -c paper/artifact/MANIFEST.sha256` → `WARNING: 7 computed checksums did NOT match` |
| Artefact manifest | It is a *paper source* manifest, not an artefact manifest: it contains **no** `paper_workspace/probes/*`, no `paper_workspace/experiments/*`, no `scripts/gen_mass_battery.py`, no `src/`, no `artifacts/`. `zenodo.json` nonetheless describes the record as "Code … and reproduction scripts". | **High** | `MANIFEST.sha256` contents (22 paths, all `paper/`) |
| Artefact metadata | `zenodo.json` / `CITATION.cff` are structurally valid and complete (title, creators, license, version, repo URL) — but both say `version 1.0.0` while no `v1.0.0` / `paper-v1.0.0` tag exists, and neither carries a DOI or a commit hash. `CITATION.cff` claims it reproduces "every number", which the four gaps above contradict. | Medium | `paper/artifact/CITATION.cff`; `git tag -l` |
| Frontend | `/ml` shows **"Delay 0.433 is the last weak family"**. 0.433 is the perfect-attribution **+PF upper-bound column** (`headline_verification.json:station_perfamily_s0`); the paper reports delay as **unsolved** at 0.323/0.352/0.335 and says explicitly "we do not solve it here". The UI also pairs "loss 0.472/0.770, quality 0.417/0.952" — 0.770 and 0.952 are different arms (exact vs +PF); the paper's exact quality is 0.913. | **High** | Rendered text of `/ml`; `MLPage.tsx:62,65`; `traceability.tex` Table II |
| Frontend | `frontend/src/data/system-metrics.json` `perFamily` (breakdown 0.965, delay 0.32, bias 0.583, drift 0.575, spike 0.578) contradicts Table II's 50% column (0.955 / 0.352 / 0.585 / 0.570 / 0.575). `0.965` exists nowhere else in the repo. | Medium | `system-metrics.json:36-44` vs `leakage-robustness.json:attrib50.per` |
| Frontend | Mitigating: `perFamily` is rendered **nowhere** (`grep -rn perFamily frontend/src` → only the JSON), so it is dead data, not a visible contradiction. The headline numbers the UI does show (0.800/0.032, 0.4595, 0.5607, 0.6952, 0.611/0.298, 0.667, 0.432–0.436) all match the paper. | Info | `SystemMetricsSection.tsx` reads only value/delta/n/status |
| Runtime | `api` and `db` are `(healthy)`; `web` is `Up 2 hours` with **no health status** — the `web` service has no `healthcheck` in `compose.yaml`. | Low | `docker compose ps`; `compose.yaml` |
| Runtime | `/live` returns 200 but emits **console errors**: repeated React duplicate-key warnings, key `ev-ASM2`. Source: `DiagnosisCard.tsx:92` uses `key={claim.evidence_id}`, and `evidence_id` is per-machine (`ev-{machine}`), so two claims citing the same machine collide. `/ml` is clean (0 console errors, 0 page errors, 0 failed requests). | Medium | screenshots `paper_workspace/screens/audit_live.png`, `audit_ml.png`; console capture; `DiagnosisCard.tsx:92`; `diagnosis/types.ts:4` |
| Runtime | Both routes serve document title `Verdandi Pixel Twin — /sim` (static title, not route-aware). Cosmetic. | Low | Playwright `page.title()` on `/ml` |
| Tests | `pytest tests/test_station_observability.py -q` → `4 passed in 2.90s`. Golden digest test `pytest tests/test_twin_split_census_topology_a.py -q` → `6 passed in 0.60s`, including `test_golden_digests_unmoved` (clean-777 and F21-777 digests). The paper's claim that pinned replay digests still pass is **verified**. | OK | verbatim above |

Severity scale: Critical = cannot reproduce / wrong artefact identity; High = a claim has no committed source or contradicts a rendered surface; Medium = fragile or undiscoverable; Low = cosmetic.

---

## 2. Must fix before submission (blocking — 8)

1. **Cite the right commit.** Replace `1d6ade5` (`testbed.tex:114`) with `bb36e5d`, push `paper/probes-2026-12-01` to `origin`, and tag it (e.g. `paper-v1.0.0`). Verify the tag resolves to a tree that contains `paper/`, `paper_workspace/probes/`, `paper_workspace/experiments/` and `paper/figures_src/`.
2. **Make the second configuration reproducible.** Merge `40759fd` (the 2-line `--variant` flag) onto the paper branch, push `paper/seed2`, and add one documented command to `paper/README.md`/`REPRODUCE.md`: `python3 scripts/gen_mass_battery.py --n-per-cell 300 --n-clean 600 --seed 1 --variant rebalanced-funnel-seeded`. Remove the `/tmp/opencode/verdandi-seed2` hardcode from `seed2_summary.py`; read the three JSONs from `artifacts/` instead of copying them.
3. **Regenerate `paper/artifact/MANIFEST.sha256`** after the final `.tex`/PDF edits, and extend it to the actual artefact set: `paper_workspace/probes/*`, `paper_workspace/experiments/*`, `scripts/gen_mass_battery.py`, `src/twin.py`, `src/config.py`, and the shard/`metadata.json` hashes (or state explicitly that the 1.05 GB battery is regenerated, not uploaded).
4. **Source the §IV-E severity paragraph.** Either commit a script that emits 0.631/0.288 and the per-family rung pairs from the 0.4595 arm, or delete the unsourced numbers (0.153/0.123, 0.140/0.140, 0.303/0.343, 1.000/0.960/0.863, 0.157/0.177/0.163) and keep only `headline_verification.json`'s 0.6319/0.2838, relabelled with its 0.4579 arm. Same treatment for the `0.702 / 0.298` half of the §V-C range.
5. **Source or drop the e2e claim in the abstract** ("0.432–0.436"). The ledger already says `no committed artifact`; an abstract number cannot be the one unsourced number.
6. **Commit the SWaT external validation** (`scripts/eval_swat_external.py` + the labels hash + the report JSON) or move the sentence to a footnote marked "not in this artefact package". Right now the only copy is in `/tmp/sota-benchmark/` and will not survive.
7. **Fix `multiroot_check.py`** to read `rec["faults"][i]["origin"]` (or restore `root_id`/`root_ids` to the record) and **assert** it, so the "we verified two origins" claim in §VII is backed by a passing check.
8. **Fix the `/ml` delay claim.** Replace "Delay 0.433 is the last weak family" with the paper's position ("delay remains unsolved at 0.323; 0.433 is the perfect-attribution upper bound"), and stop pairing exact-arm loss (0.770) with +PF quality (0.952) in one phrase. Correct or delete the unused `perFamily` block (0.965 exists nowhere).

---

## 3. Nice to have

- Intro/contribution wording: "five trivial baselines and six ablation arms" → six baselines (Table I) and five non-baseline ablation arms (B–F; `A_baseline` is duplicated across the two JSONs).
- Say "60 bins" in §IV-C for the five control families; the "180 ticks by eight channels" sentence applies only to loss/quality.
- State that the delay raw-window model assumes the incident window (tick 120) is known; the paper's "when the model sees the full response shape" is honest but a reviewer will ask.
- Add a multivariate timing baseline (or a learned per-machine change-point feature set) so 0.045 is not read as "no timing signal at all".
- Document `paper_workspace/probes/` in `paper/README.md` with a run order and expected outputs; the probe suite is currently invisible from the paper's own documentation.
- Make the probes CWD-independent (`ROOT = pathlib.Path(__file__).resolve().parents[2]` like `make_figures.py`) or fail loudly with a clear message.
- Add a `healthcheck` to the `web` service; add `e2e` probes to the artefact package as "optional, requires SWaT download".
- Fix the `/live` duplicate-key warning (`key={`${claim.evidence_id}-${i}`}` in `DiagnosisCard.tsx:92`) and make the document title route-aware.
- Put a commit hash and the eventual DOI in `zenodo.json` and `CITATION.cff`; downgrade "reproduces every number" to "reproduces every number in Tables I–II and Figs 2–4".
- Consider recording `variant_id` in the exported parquet schema so batteries are self-describing.
- The severity ledger entry (CL24) should state which arm 0.631/0.288 belongs to, so the next editor does not "fix" it to 0.284.

---

## 4. Verification log (what was actually executed)

```
git log/show/ls-tree/merge-base        cited commit vs paper tree
sha256sum -c paper/artifact/MANIFEST.sha256   7 of 22 FAILED
PYTHONPATH=. python3 paper_workspace/probes/timing_baseline.py   → 0.045 (identical)
PYTHONPATH=. python3 paper_workspace/probes/graph_baseline.py    → 0.0771 (identical)
PYTHONPATH=. python3 paper_workspace/probes/multiroot_check.py   → root_ids: null ×3
PYTHONPATH=. python3 -m pytest tests/test_station_observability.py -q
                                   → 4 passed in 2.90s
PYTHONPATH=. python3 -m pytest tests/test_twin_split_census_topology_a.py -q
                                   → 6 passed in 0.60s
docker compose ps                  → api healthy, db healthy, web up (no healthcheck)
playwright /live                   → 200, console: duplicate key `ev-ASM2` (many)
playwright /ml                     → 200, 0 console errors, 0 page errors
screenshots                        → paper_workspace/screens/audit_live.png, audit_ml.png
```
