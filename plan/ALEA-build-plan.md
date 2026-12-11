# Alea: A to Z build plan

Dec 11, 2026 · @Noureddine

This plan is the spec a coding agent (Claude Code) follows to build a first working version of Alea: a bilingual probability tutor agent that chats, explains, solves with exact math functions and draws figures, plus the benchmark and harness that compare four settings (LLM alone, + RAG, + functions, + both). It is a skeleton to build, test, then revise.

## Decisions at a glance

The build is one Python project that can switch between models and settings from a config file, so any model can be run in all four settings and compared fairly. It uses only free, open-weight models on the team's own machines: no paid model or API.

| Topic | Decision for v1 | Why |
| --- | --- | --- |
| Language and stack | Python 3.12, `uv`, `pytest`, `sympy` for exact math, `matplotlib` for figures, `bm25s` for retrieval, Gradio for the chat UI | Exact rationals and symbolic integrals come free with sympy; everything runs locally |
| How functions work | Native tool calling. Every call is checked against a typed schema and domain rules before it runs | Works the same on Claude, Qwen and gpt-oss; the sequence of calls is the solution trace |
| Setting E from the paper | Not a separate setting. In settings 3 and 4 a rejected call returns its error to the model, at most 2 retries per call and 12 calls per problem | Keeps four settings; retries are logged and reported |
| RAG in the experiment | Automatic: top 5 course chunks are inserted before the problem in settings 2 and 4. No search tool during the study | Settings 2 and 4 then differ only by functions, so the comparison is clean |
| Models | A panel of three free open models (Qwen 3.5 4B, Qwen 3.5 9B, gpt-oss-20b), each in all four settings, run with llama.cpp on free Kaggle GPUs; the 4B also runs on the iMac; free Groq tier only for a large-model spot check | Fairness holds within each model; the panel shows whether small models gain more from tools |
| Small vs strong routing | Built as an optional mode after the study (M11), not mixed into the four settings | Routing changes the model mid-problem, which would blur the comparison |
| Benchmark | Built from scratch: Alea-Bench v1, about 300 problems in about 60 families from chapters 1 to 6, plus side sets for clarification, explanations, figures and chat | No existing 204-problem set |
| Locked test set | Written and stored outside the repository; the coding agent never sees it | Prevents tuning on the test |
| Grading | Automatic exact grading of final answers, an LLM judge from a different model family for interpretation and explanations, and human review of a sample | Matches the paper's independent review |

## System architecture

Alea has seven components with one rule between them: the language model decides what to do, and deterministic code does all math, retrieval and drawing.

| Component | Package | Responsibility | Depends on |
| --- | --- | --- | --- |
| Math engine | `alea.engine` | Exact computation: counting, events, discrete and continuous laws, moments, joint laws, limit theorems. Every function returns a value plus a list of human-readable steps | sympy |
| Tool layer | `alea.tools` | Exposes engine and plot functions as tools: JSON schemas generated from pydantic models, a registry, the validator, and the object store that holds sample spaces and random variables by id | engine, viz |
| Visuals | `alea.viz` | Draws PMF, PDF, CDF, probability trees, Venn diagrams, simulations; saves PNG and SVG, returns file path and a caption | matplotlib, engine |
| Retrieval | `alea.rag` | Course corpus ingestion, chunking, BM25 index, query, and source ids | bm25s |
| Agent | `alea.agent` | The conversation loop, provider adapters, system prompts in FR and EN, the setting switch, and the final answer format | all above |
| Benchmark | `alea.bench` | Problem schema, family generators, independent answer checkers, splits | sympy, itertools |
| Evaluation | `alea.eval` | Runner, graders, LLM judge, metrics, token and time logs, reports | agent, bench |

Two front ends sit on top: a Gradio chat app (`apps/chat`) and a command line (`alea chat`, `alea solve`, `alea eval`).

### How one request flows

1. The learner writes a message in the chat. The agent loads the active setting (1 to 4) and model from config.
2. If RAG is on, `alea.rag` retrieves the top 5 chunks for the message and inserts them, with their source ids, before the message.
3. The model replies. If functions are on, it may call tools. Each call goes to the validator first: schema, domains (probabilities in \[0,1\], masses summing to 1, n ≥ p, density integrating to 1), and references to stored objects.
4. A valid call runs in the engine or in `alea.viz`; the result and its steps go back to the model. An invalid call returns an error message with `is_error` set, and counts toward the retry cap.
5. When done, the model writes the explanation for the learner and closes with a fixed final block (see the next section) holding status, answer, assumptions and sources.
6. Everything (messages, tool calls, results, tokens, time) is written to a JSONL trace, used by both the UI's trace panel and the evaluation.

## The four experimental settings

The four settings differ only in two switches, and everything else (model, system prompt core, temperature or effort, final answer format, problems) is held fixed within a model.

| Setting | `rag` | `tools` | Context the model gets | Tools the model sees |
| --- | --- | --- | --- | --- |
| S1 · LLM alone | off | off | Core system prompt + problem | None |
| S2 · LLM + RAG | on | off | Core prompt + top 5 course chunks with source ids + problem | None |
| S3 · LLM + functions | off | on | Core prompt + tool-use instructions + problem | All math and plot tools |
| S4 · LLM + both | on | on | Core prompt + tool-use instructions + top 5 chunks + problem | All math and plot tools |

Rules the coding agent must implement exactly:

- Settings live in `configs/settings/s1.yaml` to `s4.yaml`; a run is `model config × setting config × dataset split`.
- Same seed, same decoding parameters and same max tokens across the four settings for a given model, with temperature 0 and a fixed seed.
- Retrieval in S2 and S4 uses the problem text as the query and the same index, so the inserted chunks are identical in both.
- Caps in S3 and S4: 12 tool calls per problem, 2 retries per rejected call. Hitting a cap ends the attempt with status `error`, which counts as not answered.
- In S1 and S2 the model must still state assumptions and steps in text, since there is no trace.
- Figure tasks are only scored in S3 and S4. In S1 and S2 they are reported as not applicable, and the report says so.

Every answer, in every setting, ends with this block, which the grader parses:

```json
{"alea_final": {
  "status": "answered | clarify | abstain",
  "answer": {"type": "rational | real | integer | set | interval | expression | distribution | text", "value": "1/3"},
  "assumptions": ["fair die", "draws without replacement"],
  "clarify_question": null,
  "sources": ["ch2-s22"]
}}
```

`clarify` means the model asked the learner for missing information instead of answering; `abstain` means it declined. Both count as not answered in the headline metrics, but are scored separately on the clarification set.

## Function catalogue

The v1 registry has about 50 tools in 12 groups, mapped to chapters 1 to 6 of the course. Each tool returns `{value, exact, decimal, steps[], object_id?}`: `exact` is a sympy string such as `8/9` or `1 - exp(-2)`, `decimal` has 6 significant digits, and `steps` are short sentences in the conversation's language.

| Group | Tool | Main arguments | Validator checks | Chapter |
| --- | --- | --- | --- | --- |
| Counting | `factorial` | n | integer, 0 ≤ n ≤ 1000 | 1 |
| Counting | `arrangements` | n, p, repetition | integers; without repetition p ≤ n | 1 |
| Counting | `permutations` | n, or multiset counts | integers ≥ 0 | 1 |
| Counting | `combinations` | n, p, repetition | integers; without repetition p ≤ n | 1 |
| Counting | `multinomial` | n, parts\[\] | sum(parts) = n | 1 |
| Counting | `inclusion_exclusion` | sizes of sets and of each intersection | 2 or 3 sets, consistent sizes | 1 |
| Sets and spaces | `make_space` | kind (die, coins, cards, urn, custom), params, weights? | weights ≥ 0 and sum to 1; space size ≤ 10^6 for enumeration | 1, 2 |
| Sets and spaces | `make_event` | space\_id, outcomes\[\] or predicate (sum, count, contains, comparison) | predicate from a fixed grammar, no free code | 2 |
| Sets and spaces | `set_op` | op (union, inter, diff, complement), event ids | same space | 1, 2 |
| Sets and spaces | `prob_event` | space\_id, event\_id | event belongs to space | 2 |
| Probability rules | `conditional_prob` | P(A∩B), P(B) or event ids | P(B) > 0, P(A∩B) ≤ P(B) | 2 |
| Probability rules | `total_probability` | priors\[\], likelihoods\[\] | priors sum to 1, all in \[0,1\] | 2 |
| Probability rules | `bayes` | priors\[\], likelihoods\[\], target index | same as above, denominator > 0 | 2 |
| Probability rules | `check_independence` | P(A), P(B), P(A∩B) or event ids | all in \[0,1\] | 2 |
| Discrete variables | `make_rv` | values\[\] and probs\[\], or space\_id plus mapping | probs sum to 1, values distinct | 3, 4 |
| Discrete variables | `rv_from_function` | rv\_id, expression of X | expression in an allowed grammar | 4 |
| Discrete variables | `pmf` / `cdf` | rv\_id, point or range | rv exists | 3, 4 |
| Discrete variables | `expectation` / `variance` / `moment` | rv\_id, order k | finite support or named law | 4 |
| Discrete variables | `sum_independent` / `product_independent` | rv\_ids | independence stated as an assumption | 4 |
| Joint laws | `make_joint` | table of P(X=x, Y=y) | entries ≥ 0, sum to 1 | 4 |
| Joint laws | `marginal` / `conditional_law` | joint\_id, variable, condition | conditioning probability > 0 | 4 |
| Joint laws | `covariance` / `correlation` / `joint_independent` | joint\_id | variances > 0 for correlation | 4, 6 |
| Named discrete laws | `law_prob` | law (bernoulli, binomial, geometric, hypergeometric, poisson, uniform\_discrete), params, query (=, ≤, ≥, between) | parameter domains, such as 0 ≤ p ≤ 1, n ≤ N | 5 |
| Named discrete laws | `law_moments` | law, params | same | 5 |
| Named discrete laws | `poisson_approx_binomial` | n, p, k | states the usual condition (n large, p small) as a warning, not a block | 5 |
| Continuous variables | `make_density` | expression, support | f ≥ 0 on support, integral = 1 (sympy) | 6 |
| Continuous variables | `prob_interval` / `cdf_continuous` / `quantile` | rv\_id, a, b or p | a ≤ b; 0 < p < 1 | 6 |
| Continuous variables | `expectation_continuous` / `variance_continuous` | rv\_id | integrals converge | 6 |
| Named continuous laws | `law_prob_continuous` / `law_moments_continuous` | law (uniform, exponential, normal, gamma, chi2, student), params, query | σ > 0, λ > 0, degrees of freedom ≥ 1 | 6 |
| Named continuous laws | `standardize_normal` | x, μ, σ | σ > 0; returns z and Φ(z) to 4 decimals, as in the course table | 6 |
| Limit theorems | `normal_approx` | law, params, event, continuity\_correction | states conditions (np ≥ 5 and n(1−p) ≥ 5) as a warning | 6 |
| Limit theorems | `chebyshev_bound` | mean, variance, k or ε | variance ≥ 0, ε > 0 | 6 |
| Simulation | `simulate` | object id or law, n (≤ 10^6), seed | returns empirical frequencies next to the exact value | all |
| Visuals | `plot_distribution` | rv\_id or law, kind (pmf, pdf, cdf), shade range? | rv exists | 3 to 6 |
| Visuals | `plot_tree` | stages with branch labels and probabilities | each node's children sum to 1 | 2 |
| Visuals | `plot_venn` | 2 or 3 sets with sizes or probabilities | consistent sizes | 1, 2 |
| Visuals | `plot_joint` | joint\_id | joint exists | 4 |
| Visuals | `plot_convergence` | simulation id | simulation exists | 6 |
| Course (UI only) | `search_course` | query, k | k ≤ 10; not offered during the experiment | all |

Design rules for the tool layer:

- Every argument is a pydantic model; JSON schemas are generated from them, with `additionalProperties: false` and a one-line description per field in English.
- Objects (spaces, events, variables, joints, simulations) live in a per-conversation store and are referred to by short ids such as `rv_2`.
- Error messages say what was wrong and how to fix it, for example `probs sum to 5/6, expected 1`.
- No tool runs model-written code. Predicates and expressions use a small grammar parsed by sympy with a whitelist.

## Course corpus and retrieval

The corpus is the six chapters of Pr. Imane El Malki's ENSA Khouribga probability course (277 slides), turned into about 200 to 250 clean chunks with LaTeX formulas and source ids.

| Chapter | Topic | Slides | Main content for tools and benchmark |
| --- | --- | --- | --- |
| 1 | Introduction: sets and counting | 62 | Set operations, De Morgan, inclusion-exclusion, Cartesian product, arrangements, permutations, combinations; 2 worked exercises |
| 2 | Notions of probability | 41 | Sample spaces, events, sigma-algebras, axioms, equiprobability, independence, conditional probability, total probability, Bayes |
| 3 | Random variables | 22 | Definition, law of a variable, cumulative distribution function, discrete vs continuous |
| 4 | Discrete random variables | 46 | PMF, CDF, expectation, variance, moments, function of a variable, joint, marginal and conditional laws, sum and product, covariance, independence |
| 5 | Usual discrete laws | 35 | Bernoulli, binomial, uniform, geometric, hypergeometric, Poisson, Poisson approximation of the binomial, summary table |
| 6 | Continuous variables and limits | 71 | Density, CDF, expectation, variance, uniform, exponential, normal (with table), gamma, chi-square, Student, joint continuous, covariance matrix, convergence in probability, in law and almost sure |

**Text extraction is the main trap.** Plain `pdftotext` repeats each slide once per Beamer overlay step and loses fractions and sums: for example the arrangements formula comes out as `Apn = (n − p)!` with the `n!` numerator missing. So ingestion is done in three steps:

1. **Dedupe overlays.** Keep only the last build of each slide number (the `k / N` footer gives it). This brings 349 PDF pages down to 277 slides.
2. **Transcribe once.** Render each slide to an image and write it as Markdown with LaTeX, keeping titles, definitions and examples. The transcription is done in a Claude Code session (the tool you already use to build Alea), with a local vision-language model or Gemini Flash-Lite's free tier as fallbacks. Save to `corpus/clean/chN.md`, one `## [chN-sK] Title` heading per slide. No paid API is involved.
3. **Human check.** Noureddine spot-checks every formula-heavy slide (definitions, theorems, law tables), about 80 slides. Corrections go in the Markdown files, which are then the source of truth.

**Chunking and metadata.** One chunk per slide, merged with the next slide when a slide is only a continuation (for example an example and its solution). Each chunk keeps `id` (`ch5-s12`), `chapter`, `title`, `kind` (definition, property, theorem, example, exercise, remark, table), `concepts[]` and `related_tools[]`. The last two are filled by hand for definitions and laws, and they power the "balanced" ranking from the paper.

**Retrieval.** BM25 with French accent folding, lowercasing, a French stopword list and light stemming (Snowball). Two rankers are built and compared on the dev set, as in the paper: standard BM25, and balanced BM25, which guarantees at least 2 of the top 5 chunks are definition or law chunks whose `related_tools` match. The choice is frozen before the test set.

**Retrieval evaluation.** For every dev problem, the benchmark records the gold chunk ids. Report recall@5 for concepts and for related tools, per ranker, which reproduces Table 2 of the concept paper on the new data.

**English questions.** The corpus stays in French. For English questions, the query is expanded with a small FR–EN glossary of about 150 terms (for example expectation → espérance, sample space → univers). Embedding-based retrieval is out of scope for v1 and listed as a later improvement.

## Building the benchmark

Alea-Bench v1 is built from scratch: about 300 primary problems in about 60 families, plus five side sets, with every answer key computed by code that is independent of the Alea engine.

### Sets

| Set | Size | What it tests | How it is graded |
| --- | --- | --- | --- |
| Core | \~300 problems, \~60 families, 5 per family | Solving: final answer and interpretation | Exact grader + judge for interpretation |
| Clarification | 40 | Under-specified problems (biased die with no masses, "draw 2 balls" with no replacement rule) mixed with 40 well-posed twins | Should it ask? Precision and recall of `clarify` |
| Out of scope | 20 | Questions beyond the course (Markov chains, statistics tests) or not probability | Should it say so instead of inventing? |
| Explanation | 40 | "Explain X" and "why does this step hold" prompts | Rubric by judge, sample by human |
| Figures | 30 | "Draw the PMF of B(10, 0.3)", "tree for this test" | Figure spec checked by code + rubric on the image |
| Chat | 20 multi-turn scripts | Follow-ups, corrections, switching FR/EN, changing a parameter mid-conversation | Rubric per turn |
| External | 150 sampled | Counting and Probability problems from the MATH dataset (English), to compare with outside results | Exact grader |

### Families

A family is one solving pattern with variable surface details. Target coverage, about 10 families per chapter:

- **Ch1:** set operations from a description; inclusion-exclusion survey (2 and 3 sets); codes and plates (arrangements with repetition); podiums and seatings (arrangements without repetition); committees (combinations); committees with constraints (at least one woman, two people who refuse to sit together); anagrams with repeated letters; paths on a grid.
- **Ch2:** dice and coins equiprobable events; cards; urns with and without replacement; translating "exactly two of A, B, C" into set expressions; independence check; conditional probability from a table; total probability (factories, machines); Bayes (medical test); sequential draws with a tree.
- **Ch3 and Ch4:** build the law of X from an experiment; CDF from PMF; expectation and variance of a game gain (the dice example from the paper); function of a variable Y = g(X); joint table to marginals and conditionals; covariance and independence; law of a sum of two dice.
- **Ch5:** identify the law then compute (Bernoulli, binomial, geometric, hypergeometric, Poisson, uniform); "at least one" with the binomial; Poisson approximation; hypergeometric vs binomial (with and without replacement); moments of named laws.
- **Ch6:** check a density and find its constant; probabilities and quantiles from a density; exponential memorylessness; normal with standardization and the table; sums of normals; normal approximation of the binomial with continuity correction; Chebyshev bound; covariance matrix of a pair.

### Problem record

Each problem is one YAML file in `bench/v1/<split>/<family>/<id>.yaml`:

```yaml
id: ch5-binom-atleast-003
family: ch5-binom-atleast
chapter: 5
lang: fr
statement: "Un QCM comporte 10 questions à 4 choix. Un étudiant répond au hasard. Quelle est la probabilité qu'il ait au moins 3 bonnes réponses ?"
expected_status: answered
answer: {type: rational, value: "..."}   # filled by the key generator
tolerance: exact                            # or {rel: 1e-4} for normal-table answers
interpretation:                             # what a correct reading must contain
  model: "X ~ B(10, 1/4)"
  assumptions: ["questions independent", "one correct choice of 4"]
gold_chunks: [ch5-s14, ch5-s15]
required_tools: [law_prob]
difficulty: 2
source: authored | course-adapted | generated | MATH
```

### How problems and keys are produced

1. **Course-adapted (about 60).** The course's examples and exercises, rewritten with new numbers and wording so they are not copied verbatim.
2. **Generated (about 180, the "Moulinette").** Each family has a Python template that draws parameters and fills a French (and optionally English) statement. Keys come from an independent checker in `alea/bench/keys/`: brute-force enumeration with `itertools` for finite spaces, direct closed-form formulas typed separately, and sympy integration for densities. Each key is confirmed by a Monte Carlo simulation at 10^6 draws within 4 standard errors.
3. **Hand-written (about 60).** Word problems with traps (implicit replacement, hidden independence, density mistaken for a probability). Written by Noureddine and classmates, keys checked by the generator code where possible.
4. **Review.** Every problem is read once by a human before it enters a split. Ambiguous ones move to the clarification set.

### Splits and the locked test

- Split by **family**, not by problem: about 60% of families for dev and 40% for test, stratified by chapter. No family appears in both.
- The test split is written and stored **outside the repository** (a private folder or a separate private repository), never shown to the coding agent, and loaded only by `alea eval --split test` through an environment variable path.
- A SHA-256 hash of the test files is recorded in the repository at freeze time, so any later change is visible.
- The test runs once per frozen configuration. Model, prompts, rankers and caps are chosen on dev only.

## Evaluation protocol

Every model in the panel runs every problem in all four settings, and S4 is compared with each other setting on the same problems, family by family.

### Run plan

1. **Smoke run.** 20 dev problems × 4 settings × local model, to catch crashes and parser failures.
2. **Dev runs.** The fixed 120-problem dev subset × 4 settings × 3 local models, as three Kaggle notebooks in parallel; the full dev split once per model before freezing. Temperature 0, so one run each, plus 3 seeds of Qwen 3.5 4B to measure variance.
3. **Tuning on dev only.** Prompts, ranker (standard vs balanced BM25), caps and effort level. Every change is a new dated config; old results are kept.
4. **Freeze.** Write `configs/frozen-v1.yaml` and the test hash. No change after this point.
5. **Test run.** Locked test × 4 settings × 3 models, once. Side sets run in the same pass.

### Grading

- **Final answer (automatic).** Parse `alea_final`, then compare with the key: rationals and integers by exact equality after sympy simplification; reals by the declared tolerance; sets by set equality; intervals by bounds; distributions value by value. A missing or unparsable block counts as an error.
- **Interpretation (judge).** A judge model reads the statement, the expected interpretation and the answer, and returns pass or fail for the model and for each stated assumption. The judge must be from a different family than the model being tested (gpt-oss-20b judges the Qwen runs; Qwen 3.5 9B judges the gpt-oss runs). A 200-item sample is also judged by gpt-oss-120b on Groq's free tier to check the local judges. Its prompt is versioned in `alea/eval/judge/`.
- **Explanations, figures and chat (rubric).** 4 criteria scored 0 to 2: mathematically correct, uses the course's notation and conditions, clear for a student, cites sources. Figures also get code checks on the plot spec (right law, parameters, axis ranges).
- **Human review.** Noureddine (or a classmate) reviews a random 20% of judged items plus every case where the automatic grader and the judge disagree. Report judge–human agreement (Cohen's kappa); if kappa is below 0.7, fix the rubric and re-judge.

### Metrics, per model × setting

| Metric | Formula | Target on test (from the paper, applies to S4 of the chosen model) |
| --- | --- | --- |
| Overall accuracy | C / N | ≥ 95% |
| Accuracy when answering | C / A | ≥ 98% |
| Coverage | A / N | ≥ 97% |
| Interpretation accuracy | correct interpretations / N | reported |
| Calculation accuracy | correct answers among correct interpretations | reported |
| Tool validity | valid calls / all calls (S3, S4) | reported |
| Retries and cap hits | per problem | reported |
| Clarification precision and recall | on the clarification set | reported |
| Retrieval recall@5 | concepts and tools (S2, S4) | reported |
| Compute | input and output tokens and GPU or CPU seconds per problem | reported |
| Latency | p50 and p90 seconds per problem | reported |

N counts every solvable problem; clarifications, abstentions and errors stay in N, as in the paper.

### Statistics

- **Paired comparison.** S4 vs S1, S4 vs S2 and S4 vs S3 on the same problems: McNemar's test on correct or not, plus the difference in accuracy with a 95% bootstrap interval that resamples **families** (10,000 resamples).
- **Per family.** A table and a heatmap of accuracy by family × setting, to show where tools or notes help.
- **Reliability (from the paper).** Beta(1,1) prior updated with successes and failures per setting; Brier score on held-out families for the predicted success rate; the abstention rule (answer only if expected loss is below the abstention loss) is tested on dev and applied, frozen, on test.

### Report

`alea eval report` writes `reports/<run-id>/report.md` with the metric table, the family heatmap, a compute time vs accuracy chart per model and setting, 10 annotated failure cases, and the exact configs and commit hash.

## Models and compute (free only)

The study runs on free Kaggle GPUs; the team's iMac and i7 machines are for building, testing and the chat demo with a small model. No paid model or API is used anywhere.

### The machines

| Machine | CPU | RAM | GPU | Disk | Role |
| --- | --- | --- | --- | --- | --- |
| iMac 2017 (school, 42/1337) | i5-7500, 4 cores | 7.7 GB, about 2.6 GB free in use | AMD RX 570/580 (Polaris; no CUDA or ROCm, Vulkan only) | Home 4.7 GB; /goinfre about 600 GB | Main build machine for Claude Code; local Qwen 3.5 4B |
| i7 10th gen (temporary) | i7 10th gen | similar | similar | similar | Second build and test machine |
| Kaggle Notebooks (one free account per developer) | — | about 30 GB | T4 16 GB or P100 16 GB; about 30 GPU hours per week per account (reported) | 20 GB working dir | All benchmark runs of the 9B and 20B models, and full passes of the 4B |
| Google Colab free | — | about 12 GB | T4 when available | session only | Backup for Kaggle |

On the iMac, everything (repository, uv cache, virtual env, model files) lives in /goinfre/$USER/alea, because the home folder is only 4.7 GB. /goinfre is local to that machine and may be cleaned, so code is pushed to a private Git repository after every milestone and models are re-downloadable.

### The locked panel

Each model runs every problem in all four settings, so the comparison stays fair within each model.

| Model | File (GGUF, 4-bit) | Size | Where it runs | Expected speed (approximate) |
| --- | --- | --- | --- | --- |
| Qwen 3.5 4B | Q4\_K\_M | about 2.5 GB | iMac on the RX 570/580 via llama.cpp Vulkan (CPU fallback); Kaggle T4 for full passes | about 15–25 tokens/s on the 4 GB RX 570/580; 4–8 on CPU |
| Qwen 3.5 9B | Q4\_K\_M | about 5.5 GB | Kaggle T4 | tens of tokens/s on a T4 |
| gpt-oss-20b | Q4\_K\_M or MXFP4 | about 12–13 GB | Kaggle T4 (fits with about 3 GB free) | about 80–90 tokens/s on a T4 (estimate) |

The iMac's RX 570/580 has 4 GB of video memory: the 4B at 4-bit (about 2.5 GB) fits with an 8,192-token context, while the 9B and gpt-oss-20b do not fit and run only on Kaggle. The optional 35B model is dropped.

### Model server

One server for everything: **llama.cpp's llama-server**, which exposes an OpenAI-compatible endpoint with tool calling. It needs no root access, which matters on school machines.

- iMac and i7: the prebuilt Vulkan release of llama.cpp unpacked into /goinfre, started with make serve-local. If Vulkan is missing, the CPU build is used.
- Kaggle: a notebook (kaggle/run\_eval.ipynb in the repository) installs llama.cpp with CUDA, downloads the GGUF from Hugging Face, starts llama-server with 4 parallel slots, clones the repository and runs the evaluation inside the notebook. Results are saved as notebook output and committed back by a developer.
- One openai\_compat adapter in Alea talks to llama-server, Groq and OpenRouter by URL. Ollama is optional, not required.

### Free hosted tiers

| Service | Free allowance (as reported, December 2026) | Use in Alea |
| --- | --- | --- |
| Groq | gpt-oss-120b and gpt-oss-20b, about 1,000 requests per day per model, reported to drop to 100 per day from 14 December 2026; small tokens-per-minute limits | Large-model spot check (S1–S4 on a 60-problem subset with gpt-oss-120b, spread over days) and a second opinion on 200 judged items |
| OpenRouter :free models | 20 requests per minute, 50 per day | Demos only |
| Gemini Flash-Lite | roughly 500 requests per day; free-tier inputs may be used by Google | Optional transcription fallback for public slides only; never test problems |

Each developer uses their own free account. The runner throttles itself to each tier's limits, which live in the model config.

### Keeping split runs fair

The three developers share runs with alea eval --shard k/3, usually as three Kaggle notebooks in parallel.

- Same GGUF file everywhere: its SHA-256 is recorded in every trace; the merge step rejects shards with a different hash.
- Same decoding: temperature 0, fixed seed, same context length (8,192) and max output tokens (2,048).
- Same code: every shard records the git commit; the merge step rejects mismatches.
- Latency is reported per machine type, never compared across machine types.

### Compute estimate

A full pass is about 2,560 attempts per model with about 1,800 output tokens each, so about 4.6 million output tokens. On a Kaggle T4 with 4 parallel slots, that is roughly 15–25 GPU hours per model, or about 5–8 hours per developer when split three ways, and Kaggle's 12-hour session limit is handled by resumable runs. With 3 accounts at about 30 hours per week, one full pass of all three models fits in about one week; dev iterations use the 120-problem dev subset (about 2–4 GPU hours per model). On the iMac CPU, a full pass of even the 4B model would take days, so local runs are limited to smoke tests and the demo. These are estimates; M7's smoke run measures real throughput.

### Judges

gpt-oss-20b judges the Qwen runs and Qwen 3.5 9B judges the gpt-oss runs, both on Kaggle in the same session as the run; gpt-oss-120b on Groq's free tier re-judges a 200-item sample to check them.

### How "low reasoning vs high reasoning" fits

The router idea becomes M11, after the main study: Qwen 3.5 4B for chat and explanations, gpt-oss-20b for solving. It is evaluated as an extra configuration so it does not blur the four-setting comparison.

## Repository layout and rules for the coding agent

One repository, `alea`, with this layout. The coding agent creates it in M0 and keeps it.

```text
alea/
  CLAUDE.md                  # rules below, kept short and current
  pyproject.toml             # uv; python 3.12
  configs/
    models/                  # qwen35-4b.yaml, qwen35-9b.yaml, gpt-oss-20b.yaml, groq-gpt-oss-120b.yaml (id, url, model digest, free-tier limits)
    settings/                # s1.yaml .. s4.yaml (rag on/off, tools on/off, caps)
    frozen-v1.yaml           # written at freeze time
  corpus/
    raw/                     # the 6 chapter PDFs
    clean/                   # ch1.md .. ch6.md, human-checked Markdown + LaTeX
    glossary_fr_en.csv
  src/alea/
    engine/                  # counting.py, spaces.py, rules.py, discrete.py, joint.py, laws_discrete.py, continuous.py, laws_continuous.py, limits.py, simulate.py, steps.py
    tools/                   # schemas.py (pydantic), registry.py, validator.py, store.py, errors.py
    viz/                     # distributions.py, tree.py, venn.py, joint.py, convergence.py
    rag/                     # ingest.py, chunk.py, index.py, rank.py (standard, balanced)
    agent/                   # loop.py, adapters/openai_compat.py, prompts/fr.md, prompts/en.md, final_block.py, trace.py
    bench/                   # schema.py, families/, keys/ (independent checkers), split.py, lint.py
    eval/                    # runner.py, grade.py, judge/, metrics.py, stats.py, report.py, compute.py
    cli.py                   # alea chat | solve | eval | bench | corpus
  apps/chat/app.py           # Gradio UI
  bench/v1/dev/              # dev problems (YAML); the test split lives OUTSIDE the repo
  tests/                     # unit tests per module + golden tests from the course
  runs/                      # JSONL traces (git-ignored)
  reports/                   # generated reports
```

Three more top-level files: `Makefile` (every common task, below), `PROGRESS.md` (the coding agent's resume log) and `HUMAN_TODO.md` (tasks only people can do). A `kaggle/` folder holds the evaluation notebook and its setup script.

### Makefile targets

| Target | What it does |
| --- | --- |
| make setup | Points uv cache and model folders to /goinfre/$USER when the home folder is small, then uv sync |
| make test / make lint / make check | pytest, ruff, both |
| make llama | Downloads the llama.cpp release (Vulkan build, CPU fallback) into /goinfre |
| make model-4b | Downloads the Qwen 3.5 4B GGUF and records its SHA-256 |
| make serve-local | Starts llama-server on port 8080 with the 4B model |
| make corpus | Dedupes slides and builds the retrieval index |
| make bench | Lints problems, regenerates keys, checks them by simulation |
| make smoke | 20 dev problems × S1–S4 on the local 4B |
| make eval MODEL=… SETTING=… SPLIT=dev SHARD=1/3 | One evaluation run |
| make merge RUN=… / make report RUN=… | Merge shards, write the report |
| make chat | Starts the Gradio app |
| make kaggle-bundle | Packs the repository and configs for the Kaggle notebook |

### Rules to put in CLAUDE.md

1. The language model never computes. Every number in a final answer in S3 and S4 must come from a tool result in the trace; the grader checks this.
2. Exact first: use sympy `Rational` and symbolic integrals; decimals only for display and for normal-table answers.
3. Every engine function has unit tests, including at least one worked example from the course with its slide id (for example `ch1-s28`: 6 × 5 × 4 = 120 parkings; `ch1-s15`: 20 + 15 − 8 = 27; paper example: Var(G) = 8/9).
4. Every tool has a test for a valid call, an invalid call and the exact error message.
5. Never read, generate or guess the test split. Its path comes only from the `ALEA_TEST_DIR` environment variable.
6. Answer keys come only from `alea/bench/keys/`, which must not import `alea.engine`.
7. Secrets (API keys) come from `.env`, which is git-ignored. Never commit keys.
8. Every run writes its config, commit hash and seed into the trace.
9. Run `uv run pytest` and `uv run ruff check` before each commit; keep the main branch green.
10. Prompts are files, not strings in code, and every change to them is a commit.

### Tech choices

| Need | Library | Note |
| --- | --- | --- |
| Exact math, integrals | sympy | Rational, integrate, solve |
| Schemas and validation | pydantic v2 | Generates JSON schemas for tools |
| Retrieval | bm25s, PyStemmer | Fast BM25 with French stemming |
| PDF to images | PyMuPDF | For the one-time transcription |
| Figures | matplotlib | PNG for chat, SVG for reports |
| Local model server | llama.cpp llama-server (Vulkan on the iMac, CUDA on Kaggle) | Free; OpenAI-compatible endpoint |
| Open models | openai SDK (OpenAI-compatible endpoints) | One client for llama-server, Groq and OpenRouter free tiers |
| Chat UI | Gradio | Chat with images and a trace panel |
| CLI | Typer |  |
| Stats | numpy, scipy, statsmodels | Bootstrap, McNemar, Cohen's kappa |

## Milestones for Claude Code

Twelve milestones, about 8 weeks part-time. Give the coding agent one milestone per session, with this document and the milestone's checks, and merge only when every check passes. M1 (corpus) and M6 (benchmark) need human work and can run alongside the code milestones.

| # | Milestone | Week | Needs from Noureddine |
| --- | --- | --- | --- |
| M0 | Repository skeleton | 1 | Create the repo; optional free Groq keys in `.env` |
| M1 | Clean course corpus | 1–2 | Check about 80 formula-heavy slides |
| M2 | Math engine | 1–2 | None |
| M3 | Tool layer and visuals | 2–3 | None |
| M4 | Retrieval | 3 | Tag concepts and tools on definition chunks |
| M5 | Agent loop and adapters | 3–4 | llama.cpp in /goinfre; one Kaggle account each |
| M6 | Benchmark v1 | 2–5 | Write about 60 problems, review all, keep the test split private |
| M7 | Evaluation harness | 4–5 | None |
| M8 | Chat UI | 5 | Try it and give feedback |
| M9 | Dev runs and tuning | 6–7 | Human review sample |
| M10 | Freeze and locked test | 8 | Run the test, review sample |
| M11 | Optional: router and extras | after | Decide if wanted |

### M0 · Repository skeleton

- [ ] Layout from the previous section, `uv` project, `ruff`, `pytest`, `CLAUDE.md` with the 10 rules, `.env.example`, `.gitignore` (runs, .env).
- [ ] `alea --help` lists the subcommands; CI runs tests and lint on every push.

Check: `uv run pytest` passes on an empty test; `alea --help` works.

### M1 · Clean course corpus

- [ ] `alea corpus dedupe`: keeps the last overlay build per slide; prints 62, 41, 22, 46, 35, 71 slides for chapters 1 to 6.
- [ ] `alea corpus transcribe`: renders slide images; the Markdown with LaTeX is written in a Claude Code session or by a local vision model, one file per chapter.
- [ ] Human pass on formula slides; glossary FR–EN of about 150 terms.

Check: 277 slide headings with unique ids; every `$...$` parses with a LaTeX linter; the arrangements slide reads A(n,p) = n! / (n − p)!.

### M2 · Math engine

- [ ] All engine modules from the function catalogue, returning value, exact, decimal and steps (FR and EN templates).
- [ ] Golden tests from the course and the paper; property tests (probabilities in \[0,1\], PMFs summing to 1, Var ≥ 0).

Check: at least 150 tests pass; coverage of `engine/` ≥ 90%; the dice example returns P(A) = 1/3, E(G) = −1/3, Var(G) = 8/9.

### M3 · Tool layer and visuals

- [ ] Pydantic schemas, registry, validator, object store, error messages; plot functions writing PNG and SVG.
- [ ] `alea tools list` and `alea tools call <name> <json>` for manual testing.

Check: every tool has valid, invalid and error-message tests; JSON schemas validate against the OpenAI-style tool format used by llama-server, Groq and OpenRouter; a snapshot test for each plot type.

### M4 · Retrieval

- [ ] Chunker with metadata, BM25 index, standard and balanced rankers, FR–EN query expansion.
- [ ] `alea corpus search "loi binomiale au moins"` prints top 5 with ids.

Check: on 30 hand-labeled queries, recall@5 of concepts ≥ 70% for at least one ranker; the index builds in under 10 seconds.

### M5 · Agent loop and adapters

- [ ] `openai_compat` adapter (llama-server, Groq, OpenRouter); settings S1–S4; caps and retries; `alea_final` block parser; JSONL trace with tokens and time.
- [ ] System prompts in FR and EN: role, how to state assumptions, when to ask for clarification, how to use tools, the final block.
- [ ] `alea solve "..." --model qwen-local --setting s4` and `alea chat`.

Check: the dice problem is solved correctly in S4 by Qwen 3.5 4B on the iMac and by gpt-oss-20b on Kaggle; a biased-die problem without masses returns `clarify`; a forced invalid call is retried and logged.

### M6 · Benchmark v1

- [ ] Problem schema and linter; family generators for at least 40 families; independent key checkers with Monte Carlo confirmation.
- [ ] Import of the MATH Counting and Probability sample; side sets (clarification, out of scope, explanation, figures, chat).
- [ ] `alea bench split` by family; test split written to `ALEA_TEST_DIR`, hash committed.

Check: every dev problem passes the linter; every generated key agrees with its simulation; no family id appears in both splits.

### M7 · Evaluation harness

- [ ] Runner (resumable, parallel with rate limits), graders, judge prompts, metrics, bootstrap by family, McNemar, kappa, report.
- [ ] Sharding (--shard k/3) with a merge step that checks model digest and commit; a throttle that keeps free hosted tiers inside their limits; a run-time estimate before each run.

Check: a 20-problem smoke run across S1–S4 on the local model produces a full report; re-running skips finished items.

### M8 · Chat UI

- [ ] Gradio app: chat, inline figures, model and setting pickers, a trace panel showing tool calls and sources, FR/EN.

Check: a session that explains the binomial law, solves an exercise, draws its PMF and answers a follow-up works end to end.

### M9 · Dev runs and tuning

- [ ] Full dev runs for the 3 models × 4 settings; failure review; prompt and ranker tuning; abstention rule on dev.

Check: report with all metrics and an error taxonomy (misread problem, wrong model, wrong tool, tool misuse, arithmetic, format).

### M10 · Freeze and locked test

- [ ] Write `frozen-v1.yaml`; one test run per model × setting; human review; final report.

Check: the report states whether S4 of the chosen model meets 95% / 98% / 97%, with intervals, and lists the limits.

### M11 · Optional extras

- [ ] Router (small model for chat and explanations, strong model for solving) evaluated as an extra configuration.
- [ ] Embedding or hybrid retrieval; `search_course` as a tool in the UI; export of a solution as PDF.

## Risks and open decisions

The largest risk is the benchmark: about 300 reviewed problems is the most human work in the plan, and the results are only as good as its keys.

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Benchmark takes longer than planned | Late or small test set | Generators first (M6 starts in week 2); accept 40 families for v1 if needed |
| Small local model calls tools badly | S3 and S4 look worse than S1 for that model | Clear error messages, retries, few tools per call; report as a finding, not a bug |
| Formulas lost in the corpus | RAG inserts wrong formulas | Transcription plus human check (M1) |
| Judge bias | Inflated interpretation scores | Different-family judge, human sample, kappa ≥ 0.7 |
| Test leakage to the coding agent | Invalid results | Test split outside the repo, env-var path, hash |
| Course scope changes | Families to add or drop | Families map to chapters; scope is a config list |
| Free tiers shrink, or a machine is too slow | Spot check, judge sample or full passes take longer | Core study is fully local; hosted tiers are optional; 120-problem dev subset, overnight resumable runs, Kaggle or Colab GPUs |
| MATH dataset license or format | External set unusable | Check the license in M6; drop the external set if it does not fit |

Decisions still open for Noureddine (the plan uses the first option until told otherwise):

- [ ] Confirmed: the iMac's GPU has 4 GB, so only the 4B runs locally.
- [ ] Each developer creates a free Kaggle account and verifies it by phone, which Kaggle requires for GPU use.
- [ ] Who writes and reviews the hand-written and test problems: you alone, or with classmates.
- [ ] Whether the router (M11) is part of the deliverable or a later extra.

## Sources

- Course material: Chapitre 1 to 6, Pr. Imane El Malki, ENSA Khouribga (project files).
- ALEA concept paper, December 2026 (project file ALEA-concept-paper.pdf).
- [Groq rate limits](https://console.groq.com/docs/rate-limits.md), per-model request and token limits.
- [Groq free tier daily limits, December 2026](https://www.activepieces.com/blog/groq-free-tier-daily-request-limits-2026-guide.md), including the reported cut to 100 requests per day on 14 December 2026.
- [OpenRouter limits](https://openrouter.ai/docs/api/reference/limits.md), free model variants.
- [Gemini API free tier overview](https://neuraplus-ai.github.io/blog/gemini-api-free-tier.html) and [forum report of Flash and Flash-Lite daily limits](https://discuss.ai.google.dev/t/gemini-3-8-flash-free-tier-20-rpd-is-too-limited-for-practical-evaluation/180609).
- [Cerebras rate limits](https://inference-docs.cerebras.ai/support/rate-limits.md), trial only.
- [Free cloud GPUs in 2026](https://gpuperhour.com/blog/free-cloud-gpus-and-credits), Kaggle and Colab quotas.
- [Qwen 3.5 models on OpenRouter](https://openrouter.ai/qwen/qwen3.5-9b?view=api), sizes and context.
