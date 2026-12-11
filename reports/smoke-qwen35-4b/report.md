# Alea evaluation report: `smoke-qwen35-4b`

- Commit(s): a29a1b6fa288242673bc5492cedc67d722a9bb26
- Model files: qwen35-4b: 00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4
- Traces: 13; graded rows: 13

## Metrics per model × setting

| model | setting | N | accuracy | acc. when answering | coverage | raw acc. | provenance fails | tool validity | calls/problem | retries | cap hits | errors | recall@5 (gold chunk) | tokens in/out | p50 / p90 s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35-4b | s1 | 13 | 92.3% | 92.3% | 100.0% | 92.3% | 0 | – | 0.0 | 0 | 0 | 0 | – | 657 / 936 | 30 / 45 |

Accuracy = C/N; in S3/S4 an answer counts as correct only if its value appears in a tool result (provenance). Raw acc. ignores provenance. N counts solvable problems; clarifications, abstentions and errors stay in N.

## S4 versus the other settings (paired, same problems)

| model | comparison | n | S4 only | other only | McNemar p | Δ accuracy [95% family bootstrap] |
|---|---|---|---|---|---|---|

With few problems per family these intervals are wide; the smoke run is a pipeline check, not a result.

## Accuracy by family

![family heatmap](family_heatmap.png)

## Compute time vs accuracy

![compute](compute_vs_accuracy.png)

## Failure cases (first 10)

- `ch4-game-variance-c032` qwen35-4b/s1: status answered, answer `2/9`; 2/9 vs 8/9

## Configs

<details><summary>qwen35-4b / s1</summary>

```json
{
 "model": {
  "name": "qwen35-4b",
  "adapter": "openai_compat",
  "base_url": "http://127.0.0.1:8080/v1",
  "model": "qwen35-4b",
  "api_key_env": null,
  "gguf": "/goinfre/nel-mout/models/Qwen3.5-4B-Q4_K_M.gguf",
  "temperature": 0,
  "seed": 0,
  "max_tokens": 2048,
  "ctx": 16384,
  "compact_tools": true,
  "extra_body": {
   "chat_template_kwargs": {
    "enable_thinking": false
   }
  }
 },
 "setting": {
  "name": "s1",
  "rag": false,
  "tools": false,
  "k": 5,
  "ranker": "balanced",
  "max_tool_calls": 12,
  "max_retries": 2
 }
}
```
</details>

