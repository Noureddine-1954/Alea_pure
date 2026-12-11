# Final summary (2026-12-11)

- **Built:** course corpus (277 slides → 235 chunks), exact engine (sympy), 55 validated tools + 5 figure types, BM25 retrieval (standard/balanced, FR-EN expansion, recall@5 90% on 30 queries), agent loop (S1-S4, caps, retries, alea_final, JSONL traces), benchmark v1 (56 families with independent keys checked by 10^6 Monte Carlo, 237 dev problems, side sets, MATH 150), evaluation harness (runner, graders with S3/S4 provenance, judge, metrics, McNemar, family bootstrap, kappa, merge, report, taxonomy, abstention), Gradio UI, Kaggle notebook, router, PDF export.
- **Checks:** `make check` green (526 tests); `make bench` 280/280 keys agree with simulation.
- **Real model runs here:** Qwen3.5-4B on the iMac (Vulkan, ctx 16384): dice Var(G) = 8/9 in S4 via tools; clarify on a loaded die; invalid calls retried. Partial smoke S1: 12/13 correct (miss: the dice variance, 2/9).
- **Waiting for humans:** HUMAN_TODO #1-#11 (formula check, reviews, hand-made test problems, test split, smoke completion, UI check, Kaggle runs, judge review, freeze and test).
- **No test file was generated or read by the agent; no result was invented.**

# ALEA progress
## Current state
All agent-doable work of M0-M11 is done; what remains needs a human or a GPU (HUMAN_TODO #1-#11). See the final summary below.
## Next step
Human: HUMAN_TODO #7 (finish smoke), then #9 (Kaggle dev runs).
## Milestones
- [x] M0.1 Layout, uv project, ruff, pytest, CLAUDE.md, .env.example, .gitignore
- [x] M0.2 Makefile (all targets), `alea --help`, GitHub Actions CI
- [x] M1.1 `alea corpus dedupe` + PNG rendering (expect 62/41/22/46/35/71)
- [x] M1.2 Transcribe ch1
- [x] M1.3 Transcribe ch2
- [x] M1.4 Transcribe ch3
- [x] M1.5 Transcribe ch4
- [x] M1.6 Transcribe ch5
- [x] M1.7 Transcribe ch6
- [x] M1.8 Corpus lint test (277 unique ids, LaTeX parses, A(n,p) slide); formula-check list = HUMAN_TODO #2
- [x] M1.9 FR-EN glossary (~150 terms)
- [x] M2.1 engine: steps.py (FR/EN templates), counting.py
- [x] M2.2 engine: spaces.py, rules.py
- [x] M2.3 engine: discrete.py, joint.py
- [x] M2.4 engine: laws_discrete.py
- [x] M2.5 engine: continuous.py, laws_continuous.py, limits.py, simulate.py
- [x] M2.6 golden + property tests (267 engine tests, 97% coverage)
- [x] M3.1 pydantic schemas, registry, validator, store, errors
- [x] M3.2 viz: distributions, tree, venn, joint, convergence (PNG+SVG)
- [x] M3.3 `alea tools list/call`; 55 tools x valid/invalid/exact-error tests; plot snapshots
- [x] M4.1 chunker + metadata (concepts/related_tools)
- [x] M4.2 BM25 index, standard + balanced rankers, FR-EN expansion, `alea corpus search`
- [x] M4.3 30 labeled queries, recall@5 report
- [x] M5.1 openai_compat adapter, settings s1-s4 yaml, model configs
- [x] M5.2 loop with caps/retries, alea_final parser, JSONL trace
- [x] M5.3 FR/EN prompts, `alea solve`, `alea chat`
- [x] M5.4 make llama / model-4b / serve-local on the iMac; verify dice S4, clarify, retry
- [x] M6.1 problem schema + linter
- [x] M6.2 independent key checkers + Monte Carlo
- [x] M6.3 family generators (>=40, aim 60)
- [x] M6.4 ~60 course-adapted dev problems
- [x] M6.5 side sets (clarif 40, oos 20, expl 40, fig 30, chat 20)
- [x] M6.6 MATH import script (license check)
- [x] M6.7 `make bench-split` tooling (test -> $ALEA_TEST_DIR, hashes); writing the test files: waiting for human: HUMAN_TODO #6 (hand-made test problems: #4; dev review: #5)
- [x] M7.1 runner (resumable, shards, throttle, estimate)
- [x] M7.2 graders, judge prompts + runner
- [x] M7.3 metrics, bootstrap, McNemar, kappa, merge, report
- [x] M7.4 kaggle/run_eval.ipynb + setup.sh + bundle (Kaggle runs: waiting for human: HUMAN_TODO #9)
- [ ] M7.5 `make smoke` on local 4B + real report: partial (S1 13/20 run, report written); waiting for human: HUMAN_TODO #7
- [x] M8.1 Gradio app (chat, inline figures, pickers, trace panel, FR/EN, PDF button), tested with the mock model; 4B end-to-end check: waiting for human: HUMAN_TODO #8
- [x] M9.1 failure taxonomy (`alea eval taxonomy`) + abstention rule (`alea eval abstention`); dev runs and tuning: waiting for human: HUMAN_TODO #9, #10
- [x] M10.1 frozen-v1.yaml (draft), docs/TEST_PROTOCOL.md, docs/FINAL_REPORT_TEMPLATE.md; freeze + test run: waiting for human: HUMAN_TODO #11
- [x] M11.1 router (configs/models/router.yaml), search_course offered only in the UI, PDF export (`alea export`, UI button)
- [x] DONE README, final summary
## Waiting for humans
(see HUMAN_TODO.md)
## Measured facts
- 2026-12-11: reviewed the retrieval query labels and course chunk metadata. Replaced two queries about topics absent from the supplied slides with queries about convergence in probability and in distribution. On the revised 30-query set, both rankers retrieve the expected concepts for 29 queries at k=5 (97%).
- 2026-12-11: prepared 105 generated test problems and verified 165 private test problems in total, including 60 hand-authored problems. The private split passed lint. The generated hash manifest was committed in `0d14d6b`.
- 2026-12-11: corrected ambiguous dev wording on independent coin tosses, the Poisson approximation, and counting letter sequences. The Kaggle notebooks already submitted use commit `8def157`. Evaluate the revised dev wording and metadata together on a single updated bundle before freezing.
- 2026-12-11: tool selection (DECISIONS): S3/S4 tool schemas 6198 → mean 2359 tokens on 237 dev problems, 0 missing required groups. groq-qwen3.8-27b S4 now fits Groq's free tier (6.7k prompt tokens for a 1-tool answer, 3.8 s).
- 2026-12-11: 406 tests, engine coverage 97%. Full tool schema = 33.6 KB JSON (~8k tokens): too big for the 4B at ctx 8192, see M5.
- 2026-12-11: index build 0.07 s; recall@5 concepts standard 90%, balanced 90% (30 agent-labeled queries).
- 2026-12-11: llama.cpp b13171 Vulkan + Qwen3.5-4B-Q4_K_M (sha256 00fe7986…a4) on the iMac, ctx 16384: prompt 180 tok/s, generation 25.5 tok/s. S4 prompt = 9518 tokens.
- 2026-12-11: M5 checks with the real 4B (runs/dev/m5.jsonl, not committed): dice Var(G) in S4 answered 8/9 via make_rv → expectation → variance (110 s); loaded die without masses → clarify; forced invalid make_rv rejected twice, then corrected and logged. Before the "exact fractions" prompt line the model passed 0.333333 and wrote a final value (13/6) that matched no tool result: the S4 provenance grader (M7) must catch that.
- 2026-12-11: benchmark v1: 56 families (dev 35 / test 21 by family, stratified by chapter), 175 generated + 62 course-adapted dev problems, side sets 40/20/40/32/20, MATH C&P external 150 (MIT; 452 of 474 test problems have integer/fraction answers). `make bench`: 280 keys, 0 disagree with their 10^6-draw check, 12.8 s.
- 2026-12-11: partial smoke (qwen35-4b, S1, 13 problems, commit a29a1b6): accuracy 12/13, p50 30 s, p90 45 s per problem, 657/936 tokens in/out. The run was stopped by the session's low-memory guard (not by Alea); HUMAN_TODO #7 resumes it. Its traces were lost when /goinfre was wiped (2026-12-11); only `reports/smoke-qwen35-4b/` survives, so the smoke must restart from scratch.
