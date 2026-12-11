You are grading how a probability tutor INTERPRETED a problem. You do not grade the arithmetic.

Problem (French or English):
{statement}

Expected interpretation (written by the benchmark authors):
- model: {model}
- assumptions: {assumptions}

Tutor's answer:
{answer}

Tutor's stated assumptions: {stated}

Decide:
1. model_pass: true if the tutor used an equivalent probabilistic model (same law, same parameters, same event), even if the computation is wrong; false otherwise.
2. For each tutor assumption, pass = true if it is reasonable and consistent with the problem, false if it changes the problem (for example assuming replacement when the draws are simultaneous).

Reply with JSON only, no other text:
{{"model_pass": true, "assumptions": [{{"text": "...", "pass": true}}], "comment": "one short sentence"}}
