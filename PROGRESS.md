# ALEA progress
## Current state
M0-M5 done: corpus, engine, 55 tools + figures, retrieval, agent loop (S1-S4, caps, retries, alea_final, JSONL traces), local 4B on Vulkan. Next: M6 benchmark.
## Next step
M6.1: problem schema + linter + family generators (>= 40 families) in src/alea/bench/families; independent keys in bench/keys (no alea.engine import).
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
- [ ] M6.1 problem schema + linter
- [ ] M6.2 independent key checkers + Monte Carlo
- [ ] M6.3 family generators (>=40, aim 60)
- [ ] M6.4 ~60 course-adapted dev problems
- [ ] M6.5 side sets (clarif 40, oos 20, expl 40, fig 30, chat 20)
- [ ] M6.6 MATH import script (license check)
- [ ] M6.7 `make bench-split` (test -> $ALEA_TEST_DIR, hashes)
- [ ] M7.1 runner (resumable, shards, throttle, estimate)
- [ ] M7.2 graders, judge prompts + runner
- [ ] M7.3 metrics, bootstrap, McNemar, kappa, merge, report
- [ ] M7.4 kaggle/run_eval.ipynb + setup.sh + bundle
- [ ] M7.5 `make smoke` on local 4B + real report
- [ ] M8.1 Gradio app + end-to-end check with local 4B
- [ ] M9.1 failure taxonomy + analysis tooling; local 4B tuning on dev subset
- [ ] M10.1 frozen-v1.yaml, TEST_PROTOCOL.md, final report template
- [ ] M11.1 router config, search_course in UI, PDF export
- [ ] DONE README, final summary
## Waiting for humans
(see HUMAN_TODO.md)
## Measured facts
- 2026-12-11: 406 tests, engine coverage 97%. Full tool schema = 33.6 KB JSON (~8k tokens): too big for the 4B at ctx 8192, see M5.
- 2026-12-11: index build 0.07 s; recall@5 concepts standard 90%, balanced 90% (30 agent-labeled queries).
- 2026-12-11: llama.cpp b13171 Vulkan + Qwen3.5-4B-Q4_K_M (sha256 00fe7986…a4) on the iMac, ctx 16384: prompt 180 tok/s, generation 25.5 tok/s. S4 prompt = 9518 tokens.
- 2026-12-11: M5 checks with the real 4B (runs/dev/m5.jsonl, not committed): dice Var(G) in S4 answered 8/9 via make_rv → expectation → variance (110 s); loaded die without masses → clarify; forced invalid make_rv rejected twice, then corrected and logged. Before the "exact fractions" prompt line the model passed 0.333333 and wrote a final value (13/6) that matched no tool result: the S4 provenance grader (M7) must catch that.
