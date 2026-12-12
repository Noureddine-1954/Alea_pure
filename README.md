# ALEA

**Agent Logique d'Évaluation de l'Aléatoire**: a bilingual (French/English) probability tutor for the
ENSA Khouribga probability course, and a study of what course retrieval (RAG) and exact computation tools add
to an open-weight language model.

The language model never computes. With tools on, every number in a final answer must come from a tool result
(exact sympy fractions and integrals), and the grader checks it. No paid model or API is used.

## The four modes

| mode | course passages | exact tools | the model gets |
|---|---|---|---|
| S1 | – | – | instruction prompt + question |
| S2 | ✓ | – | + the 5 most relevant course passages (BM25, FR–EN) |
| S3 | – | ✓ | + the calculation and plotting tools that match the question |
| S4 | ✓ | ✓ | both |

All four answer the same benchmark problems, so the report compares them problem by problem
(McNemar test, family bootstrap interval, Wilson intervals on each accuracy).

## Quick start

Linux, no sudo. Needs [uv](https://docs.astral.sh/uv/).

```bash
make setup    # Python deps, .env, llama.cpp and Qwen3.5-4B (2.6 GB)
make cli      # the tutor, full screen in the terminal
make check    # ruff + tests
```

Online models need a free `GROQ_API_KEY` in `.env` (see `.env.example`); without one, the chat runs on the
local model. A local llama-server starts on first use and stops on exit.

```bash
uv run alea solve "On lance deux dés équilibrés. Probabilité que la somme vaille 7 ?" --setting s4
uv run alea tools call arrangements '{"n": 6, "p": 3}'    # one of the 55 tools
uv run alea corpus search "loi binomiale au moins"
```

## Evaluation

```bash
bash scripts/kaggle_run.sh qwen35-4b-chat smoke     # 20 problems × S1–S4 on a Kaggle T4
bash scripts/kaggle_run.sh qwen35-4b-chat dev120    # 120 problems × S1–S4
bash scripts/eval_modes.sh groq-gpt-oss-120b        # same comparison with a large model on Groq
```

`kaggle_run.sh` uploads the committed code, runs the notebook `kaggle/run_eval.ipynb`, downloads the traces and
writes `reports/<run>/`: `report.md`, `modes_accuracy.png` and `modes_outcomes.png`. Every trace records its
config, commit, seed and model hash, so `uv run alea eval report <run>` regrades a run from scratch.

## Benchmark

`bench/v1`: 56 problem families, each with a generator, a French statement and an answer key written
independently of the engine (`src/alea/bench/keys/`, checked by brute force or 10⁶-draw Monte Carlo).
Families are split 35 dev / 21 test. Dev has 175 generated and 62 course-adapted problems, plus side sets
(clarification, out of scope, explanation, figures, chat) and 150 MATH Counting & Probability problems.
The test split is kept outside the repository (`$ALEA_TEST_DIR`); only its SHA-256 hashes are here.

## Layout

```
src/alea/
  engine/   exact probability (counting, events, random variables, laws, limit theorems, simulation)
  tools/    the 55 tools the model can call, with validated arguments
  rag/      course chunks and BM25 retrieval
  agent/    the solve loop, model adapters, prompts
  bench/    problem families and independent answer keys
  eval/     runner, grader, statistics, report and charts
  viz/      figures (laws, trees, Venn diagrams, joint tables)
  cli.py, tui_app.py   the `alea` command and the terminal app
course_material/  the six course chapters (PDF)
corpus/     the course as clean Markdown, one file per chapter
configs/    models and the four settings
kaggle/     notebook and GPU setup
scripts/    setup, local server, evaluation runs
```
