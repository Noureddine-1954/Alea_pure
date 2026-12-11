# Decisions and deviations from the plan

- 2026-12-11 · Course PDFs stay in `course_material/` (user instruction) instead of `corpus/raw/`; path configurable with `ALEA_COURSE_DIR`.
- 2026-12-11 · Spec lives in `plan/ALEA-build-plan.md` (not `docs/`). The concept paper is absent; nothing depends on it.
- 2026-12-11 · The `.venv` stays inside the repo, which is itself on /goinfre; uv cache, Python installs, HF cache and models go to /goinfre/$USER/.cache and /goinfre/$USER/models.
- 2026-12-11 · Slides without a frame title (most of ch4, some of ch5/ch6) get the current section name from the chapter plan as heading title.
- 2026-12-11 · Local 4B runs at ctx 16384 instead of 8192. The S4 prompt (core + tool instructions + 54 tool schemas + 5 chunks + problem) is 9518 tokens, so 8192 rejects every S3/S4 call. Qwen 3.5 4B's hybrid attention keeps the KV cache small: 16384 loads on the RX 570 (4 GB, Vulkan) next to the 2.6 GB Q4_K_M. `compact_tools: true` drops nested field descriptions (22.8 KB vs 31.3 KB of JSON). The plan's "all tools in S3/S4" rule is kept.
- 2026-12-11 · Agent loop: when the answer has no parsable `alea_final` block, the model gets one format reminder (`format_retries: 1`, same in all four settings) before the attempt counts as `error`.
- 2026-12-11 · llama.cpp is the prebuilt release b13171 (ubuntu-vulkan-x64), pinned in scripts/get_llama.sh; no build, no sudo.
- 2026-12-11 · Benchmark families are listed by id in `bench/v1/split.yaml` (dev and test). The agent wrote every family template, so test families are known by design (as in the plan's "Moulinette"); what stays locked is the test files (drawn parameters) and the ~60 hand-made test problems, which exist only under `$ALEA_TEST_DIR`. No test file was ever generated in this session (ALEA_TEST_DIR unset).
- 2026-12-11 · Normal-table families only draw parameters where z is exact to 2 decimals, so the course table reading (Φ to 4 decimals) is the exact key up to 5e-5. Before this, a normal-approximation problem had z = 0.0556 → 0.06 and its key failed the 10^6 Monte Carlo check by 0.002.
- 2026-12-11 · Chapters 3 and 4 share the `ch4-*` family prefix (chapter 3 has definitions only; its examples are random variables of chapter 4 type).
- 2026-12-11 · Course-adapted problems live as statements + params in `bench/v1/sources/course_adapted.yaml`; their answers are always computed by `alea.bench.keys`, never typed by hand. Side-set twins and chat turns do the same through `key: {family, params}` and only use dev families.
- 2026-12-11 · Figures side set has 32 items (plan: 30).
- 2026-12-11 · Grading: in S3/S4 an answer counts as correct only if its value equals a result of a successful tool call (provenance); the report also shows raw accuracy without that rule. Expression keys accept an exact symbolic match or a decimal within 1e-6 relative; rational keys need exact equality (decimals are parsed as exact rationals, so 0.888889 is not 8/9).
- 2026-12-11 · Kaggle bundles have no .git: `scripts/kaggle_bundle.sh` writes a COMMIT file that traces use, so merge can still check commits.
- 2026-12-11 · `search_course` is offered only when the UI passes a search function; the experiment path never sees it (tested).
