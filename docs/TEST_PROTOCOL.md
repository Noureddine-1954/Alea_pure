# Locked test protocol (M10)

The test split is run **once** per frozen configuration. Nothing seen on test may change the system.

## Before the run
1. Finish the dev runs and tuning (M9) on dev only. Record every choice in `configs/frozen-v1.yaml`
   (ranker, prompts, caps, abstention losses) and set `status: frozen`, `frozen_on`, `commit`.
2. Write the test files (HUMAN_TODO #4 and #6): hand-made problems in `$ALEA_TEST_DIR/handmade/`,
   generated ones with `uv run alea bench split`. Commit `bench/test_hashes.txt` (hashes only, never content).
3. Recompute the hashes of the whole test folder and compare:
   `uv run python -c "from alea.bench.split import hash_test_dir; print('\n'.join(hash_test_dir('$ALEA_TEST_DIR')))"`.
   Commit the full list as `bench/test_hashes_full.txt` in the freeze commit.
4. Tag the commit: `git tag frozen-v1`.

## The run (Kaggle, humans)
- Upload the test folder as a **private** Kaggle dataset; never paste its content into a chat with a coding agent.
- In `kaggle/run_eval.ipynb` set `SPLIT = 'test'`, `SUBSET = ''`, `RUN_ID = 'test-v1-<model>'`, and
  `os.environ['ALEA_TEST_DIR'] = '/kaggle/input/<private-dataset>'` before the run cell.
- Run S1–S4 for each model, then the judge cell (judge of the other family).
- Download the run archives. Do not rerun a problem because its answer looks wrong.

## After the run
1. `uv run alea eval merge test-v1-<model>` for each model (rejects shards with another model hash or commit).
2. Human review: a random 20% of judged items plus every disagreement between the automatic grader and the judge
   (`runs/<run>/judge-*.jsonl`); record labels in `reports/<run>/human_review.csv`; compute Cohen's kappa
   (`alea.eval.stats.kappa`). If kappa < 0.7, fix the rubric, re-judge, and report both.
3. `uv run alea eval report <run-id>`, then fill `docs/FINAL_REPORT_TEMPLATE.md` → `reports/final/report.md`.
4. The report states whether S4 of the chosen model meets 95% / 98% / 97% (overall accuracy / accuracy when
   answering / coverage) with 95% intervals, and lists the limits. No number may be typed by hand: copy from
   `reports/<run>/metrics.json`.
