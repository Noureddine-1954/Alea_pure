# Tasks only humans can do

Each entry: what, exact commands, where the result goes, what it unblocks.

1. **(optional) Free API keys.** Copy `.env.example` to `.env` and fill `GROQ_API_KEY` (console.groq.com, free) and/or `OPENROUTER_API_KEY`. Unblocks: Groq spot check and judge second opinion (M7/M9). Never commit `.env`.

2. **Check transcribed formulas (M1, ~1.5 h).** Open `corpus/images/<id>.png` (run `make corpus` first) next to the matching `## [<id>]` section in `corpus/clean/chN.md` and fix any formula that differs from the slide, directly in the Markdown (it becomes the source of truth). Then run `make test`. Slides (definitions, theorems, properties, law tables; 103):
   ch1-s5, ch1-s8, ch1-s9, ch1-s25, ch1-s30, ch1-s31, ch1-s36, ch1-s41, ch1-s42, ch1-s47, ch1-s52, ch1-s53, ch1-s59, ch2-s4, ch2-s6, ch2-s8, ch2-s13, ch2-s15, ch2-s17, ch2-s18, ch2-s21, ch2-s22, ch2-s24, ch2-s25, ch2-s27, ch2-s29, ch2-s36, ch2-s37, ch3-s5, ch3-s13, ch3-s16, ch3-s17, ch3-s21, ch4-s3, ch4-s4, ch4-s7, ch4-s9, ch4-s10, ch4-s14, ch4-s16, ch4-s18, ch4-s19, ch4-s20, ch4-s21, ch4-s24, ch4-s28, ch4-s29, ch4-s30, ch4-s32, ch4-s35, ch4-s37, ch4-s39, ch4-s41, ch4-s42, ch4-s46, ch5-s3, ch5-s7, ch5-s11, ch5-s12, ch5-s19, ch5-s20, ch5-s22, ch5-s26, ch5-s30, ch5-s32, ch5-s35, ch6-s3, ch6-s6, ch6-s8, ch6-s9, ch6-s10, ch6-s11, ch6-s12, ch6-s15, ch6-s16, ch6-s17, ch6-s19, ch6-s20, ch6-s24, ch6-s25, ch6-s26, ch6-s27, ch6-s31, ch6-s33, ch6-s36, ch6-s38, ch6-s39, ch6-s40, ch6-s41, ch6-s42, ch6-s43, ch6-s44, ch6-s45, ch6-s47, ch6-s51, ch6-s53, ch6-s55, ch6-s56, ch6-s58, ch6-s59, ch6-s61, ch6-s62, ch6-s63.
   Also read `docs/COURSE_ERRATA.md` (possible errors on the slides themselves) and decide, with the teacher if needed, whether the corpus should keep the slide text or a corrected version. Unblocks: final corpus for M4/M9 (work continues meanwhile).

## 3. Review chunk metadata and retrieval labels
Unblocks: frozen ranker choice (M9/M10).
1. Open `corpus/chunk_meta.yaml` (concepts/tools per slide range) and fix any wrong tag.
2. Open `bench/v1/retrieval/queries.yaml` (30 queries labeled by the agent) and correct the expected concepts.
3. Run `uv run alea corpus recall` and paste the output in PROGRESS.md "Measured facts".
