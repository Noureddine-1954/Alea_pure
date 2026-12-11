# ALEA

A bilingual (French/English) probability tutor agent for the ENSA Khouribga probability course, and the study that
measures what course retrieval (RAG) and exact computation tools add to small open-weight models.

The language model never computes: in settings S3 and S4 every number of a final answer must come from a tool
result (exact sympy rationals and integrals), and the grader checks it. No paid model or API is used anywhere.

Spec: `plan/ALEA-build-plan.md` · progress: `PROGRESS.md` · tasks for humans: `HUMAN_TODO.md` · deviations: `docs/DECISIONS.md`.

## Setup (iMac or any Linux box, no sudo)

```bash
git clone git@github.com:Noureddine-1954/Alea_pure.git && cd Alea_pure   # on /goinfre/$USER
make setup   # uv sync, .env from ~/env (else copy .env.example), llama.cpp (Vulkan) + Qwen3.5-4B (2.6 GB) into /goinfre/$USER
make check   # ruff + pytest (-n 2)
```

`make run` / `make cli` start llama-server (127.0.0.1:8080, ctx 16384, all layers on the GPU) when it is not
already up, and stop it on exit. Never run the model and `make check` at the same time on the 7.7 GB iMac.

## Using it

```bash
uv run alea solve "On lance deux dés équilibrés. Probabilité que la somme vaille 7 ?" --setting s4
make run                            # (= make web) web chat on http://127.0.0.1:7860 (apps/chat: one HTML page + stdlib server)
make cli                            # terminal chat, full screen (ARGS="--plain": line mode with menus)
uv run alea tools list              # the 55 tools; `alea tools call arrangements '{"n": 6, "p": 3}'`
uv run alea corpus search "loi binomiale au moins"
```

## Make targets

| target | what it does |
|---|---|
| `setup` (= `install`) | deps, `.env`, llama.cpp, 4B model; skips what is already there |
| `run` (= `web`), `cli` | chat in the browser / terminal (starts the model server if needed) |
| `lint`, `format`, `check` | ruff check, ruff fix, ruff + pytest (before every commit) |
| `clean`, `fclean` | caches; plus `.venv`, llama.cpp and models (never `runs/`, `reports/`, `.env`) |

Study commands (one-off, no make target): `uv run alea bench lint && uv run alea bench keys --check` (keys vs
simulation), `uv run alea bench split` (test only to `$ALEA_TEST_DIR`), `uv run alea corpus dedupe --render`
(slide images), `uv run alea eval run|merge|report ...`, `bash scripts/kaggle_bundle.sh`.
| `smoke` | 20 dev problems × S1–S4 on the local 4B, then a report |
| `eval`, `merge`, `report` | one run (`MODEL= SETTING= SPLIT= SHARD=k/n RUN=`), merge shards, write `reports/<run>/report.md` |
| `chat` | web chat: `index.html` + `server.py` (standard library) |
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

1. `bash scripts/kaggle_bundle.sh` on a clean commit → upload `kaggle/bundle/alea.tar.gz` as a Kaggle dataset `alea-bundle`.
2. Open `kaggle/run_eval.ipynb` on Kaggle (GPU T4, Internet on), add the dataset, set MODEL / SHARD / SUBSET in the first cell, run all.
   It installs llama.cpp (CUDA), downloads the GGUF, starts llama-server with 4 slots, runs S1–S4 on its shard, then judges with a model of the other family.
3. Download the output `alea-runs-*.tar.gz` of each shard, unpack into `runs/`, then `uv run alea eval merge <run-id>` (rejects shards with a different model hash or commit) and `uv run alea eval report <run-id>`.

## Reproducing a report

Traces (`runs/<run-id>/<model>/<setting>/shard-*.jsonl`) hold the config, commit, seed and model SHA-256 of every
attempt. `uv run alea eval report <run-id>` regrades them from the problem files and rewrites `reports/<run-id>/`
(metrics, S4-vs-others McNemar + family bootstrap, family heatmap, compute chart, failure cases, configs).
