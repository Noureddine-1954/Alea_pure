# ALEA

**Agent Logique d'Évaluation de l'Aléatoire**: a probability tutor for the ENSA Khouribga probability course,
in French or English, that runs in your terminal.

Ask it a probability question. It explains the method with the course's notation, cites the slides it used, and
draws figures (laws, trees, Venn diagrams). The language model never does arithmetic: in modes S3 and S4 every
number comes from an exact calculation engine (sympy fractions and integrals). No paid model or API is used.

---

## 1. What you need

| | |
|---|---|
| System | Linux x86-64 (Ubuntu or similar). No admin rights (sudo) needed. |
| Tools | `git`, `curl`, `tar`, `make` (usually already installed) |
| uv | the Python manager. Check with `uv --version`. If missing: `curl -LsSf https://astral.sh/uv/install.sh \| sh`, then open a new terminal. |
| Disk | about 4 GB free (Python packages, llama.cpp, the 2.6 GB local model) |
| Optional | a free Groq account, for fast online answers (step 3) |
| Optional | a GPU with Vulkan, for a faster local model; without one it runs on the CPU (see Troubleshooting) |

You do **not** need to install Python yourself: uv downloads the right version (3.12).

## 2. Install

```bash
git clone <this repository's URL> Alea_pure
cd Alea_pure
make install
```

`make install` downloads the Python packages, llama.cpp and the local model (Qwen 3.5 4B, 2.6 GB). The first run
takes a few minutes; running it again skips what is already there, and resumes an interrupted model download.

**Not at 42 / no `/goinfre` folder?** Large files go to `/goinfre/$USER` by default. Choose another folder
before installing, and in every new terminal (or add the line to your `~/.bashrc`):

```bash
export GOINFRE=$HOME/alea-data
```

## 3. Online models (optional, recommended)

Without a key, ALEA uses the local model only: it works, but slowly (a minute or more per answer).
With a free Groq key, most answers take a few seconds.

1. Create a free account at <https://console.groq.com> and open **API Keys** → **Create API Key**.
2. In the project folder: `cp .env.example .env`
3. Open `.env` and paste the key after `GROQ_API_KEY=` (no quotes, no spaces).

`.env` is never committed to git. Keep the key private.

## 4. Run

```bash
make run
```

The app opens full screen. Type a question and press **Enter**. Try:

> On lance deux dés équilibrés. Quelle est la probabilité que la somme vaille 7 ?

### In the app

| key / command | what it does |
|---|---|
| **Enter** | send the question |
| **Ctrl+J** | new line inside a question (pasting several lines also works) |
| **↑ / ↓** | previous / next question you asked |
| **Ctrl+N** or `/new` | new conversation |
| **Ctrl+T** or `/theme` | dark ↔ light colours |
| **Ctrl+O** or `/open` | open the last figure in your image viewer |
| **Ctrl+P** | list of all commands |
| `/model`, `/mode`, `/lang` | change model, mode or language (or use the three menus under the input box) |
| **Ctrl+Q** or `/quit` | leave |

Changing the model, mode or language keeps the conversation. Figures are saved in `runs/figures/`.

### Models

| menu entry | what it is |
|---|---|
| Online, local backup | **default.** Qwen 27B on Groq; switches to the local model when Groq is unavailable or busy |
| Online, fast | Qwen 27B on Groq only |
| Online, strongest | gpt-oss 120B on Groq only |
| Local, no limits | Qwen 3.5 4B on your machine; started automatically, stopped when you quit |

The Groq entries appear only when `GROQ_API_KEY` is set; the local one only after `make install`.

### Modes

| mode | course passages | exact tools | use it for |
|---|---|---|---|
| **S4** (default) | ✓ | ✓ | the most reliable answers |
| S3 | – | ✓ | exact calculations without the course text |
| S2 | ✓ | – | explanations close to the course |
| S1 | – | – | the model alone (fastest, least reliable) |

### Other ways to run it

```bash
make run ARGS="--theme light"                  # light colours from the start
make run ARGS="--plain"                        # simple line mode, no full screen
make run ARGS="--model qwen35-4b-chat --setting s3 --lang en"
uv run alea solve "Probabilité d'obtenir au moins un 6 en 4 lancers ?"   # one question, then exit
uv run alea tools call combinations '{"n": 10, "p": 4}'                 # call one of the 55 tools directly
uv run alea corpus search "loi binomiale"                               # search the course
```

## 5. Troubleshooting

| problem | fix |
|---|---|
| `uv: command not found` | install uv (section 1) and open a new terminal |
| `no model is set up` | add `GROQ_API_KEY` to `.env` (section 3) or run `make install` |
| Online answers suddenly slow | Groq's free tier allows a limited number of tokens per minute; long answers (S4, several tool calls) can exceed it, and ALEA then continues on the local model. Wait a minute, or use S1–S3 for short questions. |
| The local model fails to start | read the log: `$GOINFRE/llama-server.log` (by default `/goinfre/$USER/llama-server.log`) |
| No GPU / Vulkan error | use the CPU build: `rm -rf "${GOINFRE:-/goinfre/$USER}/llama.cpp"` then `LLAMA_FLAVOR=x64 make install` |
| Port 8080 already in use | another program uses it; ALEA expects its local server there. Close the other program. |
| Strange characters or no colours | use a terminal with UTF-8 and true colour (GNOME Terminal, Kitty, Alacritty, VS Code), or `make run ARGS="--plain"` |
| Start from scratch | `make fclean && make install` |

`make help` lists every command.

## For developers

```bash
make lint      # ruff lint + format check, before every commit
make format    # fix what can be fixed automatically
make clean     # remove caches
```

```
src/alea/
  engine/   exact probability: counting, events, random variables, laws, limit theorems, simulation
  tools/    the 55 tools the model can call, with validated arguments
  rag/      course chunks and BM25 search (French–English)
  agent/    the answer loop, model connections, prompts (prompts/*.md)
  viz/      figures
  cli.py    the `alea` command;  tui_app.py  the full-screen app;  ui.py  the chat session
configs/
  models/   one file per model in the menu
  settings/ s1–s4: course passages on/off, tools on/off
corpus/     the course as clean Markdown, one file per chapter (what ALEA searches)
course_material/   the six course chapters (PDF)
scripts/    download llama.cpp and the model, start the local model server
runs/       created when you use the app: figures and question history (not in git)
```
