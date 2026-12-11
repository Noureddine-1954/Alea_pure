# Decisions and deviations from the plan

- 2026-12-11 · Course PDFs stay in `course_material/` (user instruction) instead of `corpus/raw/`; path configurable with `ALEA_COURSE_DIR`.
- 2026-12-11 · Spec lives in `plan/ALEA-build-plan.md` (not `docs/`). The concept paper is absent; nothing depends on it.
- 2026-12-11 · The `.venv` stays inside the repo, which is itself on /goinfre; uv cache, Python installs, HF cache and models go to /goinfre/$USER/.cache and /goinfre/$USER/models.
- 2026-12-11 · Slides without a frame title (most of ch4, some of ch5/ch6) get the current section name from the chapter plan as heading title.
- 2026-12-11 · Local 4B runs at ctx 16384 instead of 8192. The S4 prompt (core + tool instructions + 54 tool schemas + 5 chunks + problem) is 9518 tokens, so 8192 rejects every S3/S4 call. Qwen 3.5 4B's hybrid attention keeps the KV cache small: 16384 loads on the RX 570 (4 GB, Vulkan) next to the 2.6 GB Q4_K_M. `compact_tools: true` drops nested field descriptions (22.8 KB vs 31.3 KB of JSON). The plan's "all tools in S3/S4" rule is kept.
- 2026-12-11 · Agent loop: when the answer has no parsable `alea_final` block, the model gets one format reminder (`format_retries: 1`, same in all four settings) before the attempt counts as `error`.
- 2026-12-11 · llama.cpp is the prebuilt release b13171 (ubuntu-vulkan-x64), pinned in scripts/get_llama.sh; no build, no sudo.
