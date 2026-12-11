# ALEA: every common task. `make help` lists targets.
SHELL := /bin/bash
GOINFRE ?= /goinfre/$(USER)
export UV_CACHE_DIR ?= $(GOINFRE)/.cache/uv
export UV_PYTHON_INSTALL_DIR ?= $(GOINFRE)/.cache/uv-python
export HF_HOME ?= $(GOINFRE)/.cache/huggingface
export MPLCONFIGDIR ?= $(GOINFRE)/.cache/matplotlib
LLAMA_DIR ?= $(GOINFRE)/llama.cpp
MODELS_DIR ?= $(GOINFRE)/models
MODEL_4B_REPO ?= unsloth/Qwen3.5-4B-GGUF
MODEL_4B_FILE ?= Qwen3.5-4B-Q4_K_M.gguf
CTX ?= 16384
NGL ?= 99
PORT ?= 8080
MODEL ?= qwen35-4b
SETTING ?= s4
SPLIT ?= dev
SHARD ?= 1/1
RUN ?=
UV := uv run

.PHONY: help env setup test lint format check llama model-4b serve-local corpus corpus-images bench bench-split smoke eval merge report chat kaggle-bundle

help: ## List targets
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n",$$1,$$2}'

ENV_SRC ?= $(HOME)/env
env: ## Copy $(ENV_SRC) to .env (mode 600); never overwrites an existing .env
	@if [ -e .env ]; then echo ".env exists, left unchanged (rm it to recopy)"; \
	elif [ ! -f "$(ENV_SRC)" ]; then echo "no $(ENV_SRC); set ENV_SRC=<file>" >&2; exit 1; \
	else install -m 600 "$(ENV_SRC)" .env && echo ".env created from $(ENV_SRC)"; fi

setup: ## Install Python 3.12 + deps under /goinfre (uv sync)
	mkdir -p $(UV_CACHE_DIR) $(HF_HOME) $(MPLCONFIGDIR) $(MODELS_DIR)
	uv sync

test: ## Run pytest (2 workers)
	nice $(UV) pytest -n 2

lint: ## Ruff lint + format check
	$(UV) ruff check .
	$(UV) ruff format --check .

format: ## Ruff autofix + format
	$(UV) ruff check --fix .
	$(UV) ruff format .

check: lint test ## Lint + tests

llama: ## Download llama.cpp release (Vulkan build, pinned tag) into /goinfre
	LLAMA_DIR=$(LLAMA_DIR) bash scripts/get_llama.sh

model-4b: ## Download Qwen 3.5 4B GGUF and record its SHA-256
	MODELS_DIR=$(MODELS_DIR) MODEL_4B_REPO=$(MODEL_4B_REPO) MODEL_4B_FILE=$(MODEL_4B_FILE) bash scripts/get_model.sh

serve-local: ## Start llama-server on :8080 with the 4B model
	LLAMA_DIR=$(LLAMA_DIR) MODELS_DIR=$(MODELS_DIR) MODEL_4B_FILE=$(MODEL_4B_FILE) PORT=$(PORT) CTX=$(CTX) NGL=$(NGL) bash scripts/serve_local.sh

corpus: ## Dedupe slides, render PNGs, build the retrieval index
	$(UV) alea corpus dedupe --render
	$(UV) alea corpus index

bench: ## Lint problems, regenerate keys, check keys by simulation
	$(UV) alea bench lint
	$(UV) alea bench keys --check

bench-split: ## Split families dev/test; test goes ONLY to $$ALEA_TEST_DIR
	$(UV) alea bench split

smoke: ## 20 dev problems x S1-S4 on the local 4B
	for s in s1 s2 s3 s4; do nice $(UV) alea eval run --model qwen35-4b --setting $$s --split dev --subset smoke --run-id smoke-qwen35-4b || exit 1; done
	$(UV) alea eval report --run-id smoke-qwen35-4b

eval: ## One run: make eval MODEL=.. SETTING=.. SPLIT=dev SHARD=1/3
	nice $(UV) alea eval run --model $(MODEL) --setting $(SETTING) --split $(SPLIT) $(if $(SHARD),--shard $(SHARD),) $(if $(RUN),--run-id $(RUN),) $(EXTRA)

merge: ## Merge shards: make merge RUN=..
	$(UV) alea eval merge --run-id $(RUN)

report: ## Write the report: make report RUN=..
	$(UV) alea eval report --run-id $(RUN)

chat: ## Start the Gradio chat UI (start make serve-local first, in another terminal)
	$(UV) python apps/chat/app.py

kaggle-bundle: ## Pack repo + configs for the Kaggle notebook
	bash scripts/kaggle_bundle.sh
