# ALEA: final report (locked test, frozen-v1)

> Fill every `<…>` from `reports/test-v1-*/metrics.json` and `report.md`. Never type a number that is not in those files.

## 1. Setup
- Frozen config: `configs/frozen-v1.yaml` (commit `<…>`, frozen on `<…>`); test hash list: `bench/test_hashes_full.txt`.
- Models and files (SHA-256): `<…>`. Hardware: Kaggle `<T4/P100>`, llama.cpp `<tag>`.
- Test set: `<N>` problems (`<n_generated>` generated in `<k>` families, `<n_handmade>` hand-made), side sets `<…>`.

## 2. Headline (S4 of the chosen model)
| metric | target | result | 95% interval | met? |
|---|---|---|---|---|
| overall accuracy C/N | ≥ 95% | <…> | <…> | <…> |
| accuracy when answering C/A | ≥ 98% | <…> | <…> | <…> |
| coverage A/N | ≥ 97% | <…> | <…> | <…> |

## 3. All models × settings
<paste the metrics table from report.md>

## 4. What RAG and tools add (paired, family bootstrap)
<paste the S4 vs S1/S2/S3 table; one sentence per model>

## 5. Interpretation, clarification, explanations, figures, chat
- Interpretation accuracy (judge `<…>`; kappa with humans `<…>`): <…>
- Clarification precision / recall: <…>
- Rubric scores (explanation, figures, chat): <…>

## 6. Failures
Error taxonomy (misread problem, wrong model, wrong tool, tool misuse, arithmetic, format): <table>. Ten annotated cases: <…>.

## 7. Compute
Tokens and seconds per problem, p50/p90 latency per model and setting (per machine type only): <…>.

## 8. Limits
- Benchmark written by the team (families known to the coding agent; parameters and hand-made problems locked).
- Course slides transcribed by an agent and spot-checked by a human (HUMAN_TODO #2); possible slide errata in `docs/COURSE_ERRATA.md`.
- Judges are 9B/20B models; kappa above. Small number of problems per family → wide intervals.
- <anything else observed>
