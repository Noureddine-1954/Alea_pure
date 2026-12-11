# ALEA

A bilingual (French/English) probability tutor agent for the ENSA Khouribga probability course, and the study that
measures what course retrieval (RAG) and exact computation tools add to small open-weight models.

The language model never computes: in settings S3 and S4 every number of a final answer must come from a tool
result (exact sympy rationals and integrals), and the grader checks it. No paid model or API is used anywhere.

Spec: `plan/ALEA-build-plan.md` · progress: `PROGRESS.md` · tasks for humans: `HUMAN_TODO.md` · deviations: `docs/DECISIONS.md`.

## Setup (iMac or any Linux box, no sudo)

```bash
git clone git@github.com:Noureddine-1954/Alea_pure.git && cd Alea_pure   # on /goinfre/$USER
make setup          # uv sync; caches go to /goinfre/$USER/.cache
cp .env.example .env  # optional: GROQ_API_KEY / OPENROUTER_API_KEY (free tiers), ALEA_TEST_DIR
make check          # ruff + pytest (-n 2)
```

Local model (RX 570/580, 4 GB, Vulkan):

```bash
make llama          # prebuilt llama.cpp (Vulkan, pinned tag) into /goinfre/$USER/llama.cpp
make model-4b       # Qwen3.5-4B-Q4_K_M.gguf (2.6 GB) + its SHA-256 into /goinfre/$USER/models
make serve-local    # llama-server on 127.0.0.1:8080, ctx 16384, all layers on the GPU
```

Never run `make serve-local` and `make check` at the same time on the 7.7 GB iMac.

## Using it

```bash
uv run alea solve "On lance deux dés équilibrés. Probabilité que la somme vaille 7 ?" --setting s4
uv run alea chat --lang en          # terminal chat
make chat                           # Gradio UI on http://127.0.0.1:7860 (chat, figures, trace panel)
uv run alea tools list              # the 55 tools; `alea tools call arrangements '{"n": 6, "p": 3}'`
uv run alea corpus search "loi binomiale au moins"
```

## Make targets

| target | what it does |
|---|---|
| `setup`, `test`, `lint`, `check` | environment, tests (2 workers, nice), ruff, both |
| `llama`, `model-4b`, `serve-local` | local llama.cpp + 4B model + server |
| `corpus` | dedupe slide PDFs (277 slides), render images, rebuild the chunk index |
| `bench` | lint all dev problems and confirm every key by brute force / 10^6-draw Monte Carlo |
| `bench-split` | write dev problems; test problems only to `$ALEA_TEST_DIR` (+ hashes) |
| `smoke` | 20 dev problems × S1–S4 on the local 4B, then a report |
| `eval`, `merge`, `report` | one run (`MODEL= SETTING= SPLIT= SHARD=k/n RUN=`), merge shards, write `reports/<run>/report.md` |
| `chat` | Gradio app |
| `kaggle-bundle` | pack the committed repo for the Kaggle notebook |

## The four settings

| | rag | tools | the model gets |
|---|---|---|---|
| S1 | off | off | core prompt + problem |
| S2 | on | off | + top-5 course chunks (balanced BM25, FR–EN query expansion) |
| S3 | off | on | + tool instructions and all 54 math/plot tools |
| S4 | on | on | both |

Configs: `configs/settings/s1..s4.yaml` (caps: 12 tool calls, 2 retries per rejected call) and
`configs/models/*.yaml` (temperature 0, seed 0). Prompts are files in `src/alea/agent/prompts/`.
Every answer ends with an `alea_final` JSON block (status answered / clarify / abstain, typed answer, assumptions, sources).

## Benchmark

`bench/v1`: 56 families (generator + French statement + an answer key written independently of the engine in
`src/alea/bench/keys/`, each confirmed by brute force or 10^6-draw Monte Carlo), split by family (35 dev / 21 test).
Dev = 175 generated + 62 course-adapted problems, plus side sets (clarification 40, out of scope 20, explanation 40,
figures 32, chat 20) and 150 MATH Counting & Probability problems (MIT). The locked test split lives only under
`$ALEA_TEST_DIR`; the repository keeps its SHA-256 in `bench/test_hashes.txt`.

## Running the study on Kaggle

1. `make kaggle-bundle` on a clean commit → upload `kaggle/bundle/alea.tar.gz` as a Kaggle dataset `alea-bundle`.
2. Open `kaggle/run_eval.ipynb` on Kaggle (GPU T4, Internet on), add the dataset, set MODEL / SHARD / SUBSET in the first cell, run all.
   It installs llama.cpp (CUDA), downloads the GGUF, starts llama-server with 4 slots, runs S1–S4 on its shard, then judges with a model of the other family.
3. Download the output `alea-runs-*.tar.gz` of each shard, unpack into `runs/`, then `make merge RUN=<run-id>` (rejects shards with a different model hash or commit) and `make report RUN=<run-id>`.

## Reproducing a report

Traces (`runs/<run-id>/<model>/<setting>/shard-*.jsonl`) hold the config, commit, seed and model SHA-256 of every
attempt. `uv run alea eval report <run-id>` regrades them from the problem files and rewrites `reports/<run-id>/`
(metrics, S4-vs-others McNemar + family bootstrap, family heatmap, compute chart, failure cases, configs).
