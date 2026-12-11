# ALEA: rules for coding agents

Spec: `plan/ALEA-build-plan.md`. Resume log: `PROGRESS.md`. Human tasks: `HUMAN_TODO.md`. Deviations: `docs/DECISIONS.md`.

## Plan rules
1. The language model never computes. In S3/S4 every number in a final answer must come from a tool result in the trace; the grader checks this.
2. Exact first: sympy `Rational` and symbolic integrals; decimals only for display and normal-table answers.
3. Every engine function has unit tests, incl. one course example with its slide id (`ch1-s28`: 6*5*4 = 120; `ch1-s15`: 20+15-8 = 27; paper: Var(G) = 8/9).
4. Every tool has a test for a valid call, an invalid call and the exact error message.
5. Never read, generate or guess the test split. Its path comes only from `ALEA_TEST_DIR`.
6. Answer keys come only from `src/alea/bench/keys/`, which must not import `alea.engine`.
7. Secrets come from `.env` (git-ignored). Never commit keys.
8. Every run writes its config, commit hash and seed into the trace.
9. `make check` (pytest + ruff) before each commit; main stays green.
10. Prompts are files (`src/alea/agent/prompts/`), not strings in code; every change is a commit.

## Hard rules
- No paid models or APIs; no anthropic/paid SDK as a runtime dependency. Only llama-server, Kaggle/Colab, free Groq/OpenRouter.
- Never invent results, scores, model outputs or human reviews; log needed runs in HUMAN_TODO.md.
- No sudo / system installs; nothing outside the repo and /goinfre/$USER.
- Never skip or weaken a failing test; fix code or a wrong expectation and say which.
- Machine: 7.7 GB RAM, 4 GB VRAM (Vulkan). Never run llama-server and the full test suite together; pytest -n 2 max; `nice` long jobs.
