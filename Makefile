# ALEA. Daily commands only; one-off study commands are plain `uv run alea ...` (see README).
SHELL := /bin/bash
GOINFRE ?= /goinfre/$(USER)
export GOINFRE
export UV_CACHE_DIR ?= $(GOINFRE)/.cache/uv
export UV_PYTHON_INSTALL_DIR ?= $(GOINFRE)/.cache/uv-python
export HF_HOME ?= $(GOINFRE)/.cache/huggingface
export MPLCONFIGDIR ?= $(GOINFRE)/.cache/matplotlib
export LLAMA_DIR ?= $(GOINFRE)/llama.cpp
export MODELS_DIR ?= $(GOINFRE)/models
export MODEL_4B_REPO ?= unsloth/Qwen3.5-4B-GGUF
export MODEL_4B_FILE ?= Qwen3.5-4B-Q4_K_M.gguf
export PORT ?= 8080
ENV_SRC ?= $(HOME)/env
MODEL ?= qwen35-4b
SETTING ?= s4
UV := uv run

.PHONY: setup install run web cli lint format check clean fclean

setup: ## Python deps, .env from ~/env, llama.cpp and the 4B model (skips what is already there)
	mkdir -p $(UV_CACHE_DIR) $(HF_HOME) $(MPLCONFIGDIR) $(MODELS_DIR)
	uv sync
	@if [ ! -e .env ] && [ -f "$(ENV_SRC)" ]; then install -m 600 "$(ENV_SRC)" .env && echo ".env created from $(ENV_SRC)"; fi
	bash scripts/get_llama.sh
	bash scripts/get_model.sh

install: setup

run: web

web: ## Chat in the browser (http://127.0.0.1:7860); starts the model server if needed
	bash scripts/with_server.sh $(UV) python apps/chat/app.py

cli: ## Chat in the terminal: make cli [MODEL=..] [SETTING=s1..s4]
	bash scripts/with_server.sh $(UV) alea chat --model $(MODEL) --setting $(SETTING)

lint: ## Ruff lint + format check
	$(UV) ruff check .
	$(UV) ruff format --check .

format: ## Ruff autofix + format
	$(UV) ruff check --fix .
	$(UV) ruff format .

check: lint ## Lint + tests (before every commit; never while the model server runs)
	nice $(UV) pytest -n 2

clean: ## Remove caches and build leftovers (keeps runs/, reports/, .env, models)
	rm -rf .pytest_cache .ruff_cache .coverage htmlcov dist kaggle/bundle reports/_scratch
	find . -name __pycache__ -type d -not -path './.venv/*' -prune -exec rm -rf {} +

fclean: clean ## Also remove .venv, llama.cpp and downloaded models (make setup restores them)
	rm -rf .venv $(LLAMA_DIR) $(MODELS_DIR)
