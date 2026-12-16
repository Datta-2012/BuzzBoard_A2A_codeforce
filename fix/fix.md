# Fix: Preserve the authoritative brief, propagate required claims, and verify before shipping

## What changed

Two changes, scoped as one fix to the information contract between agents:

1. **The original business brief is kept in LangGraph state through all three agents**, not just handed forward implicitly. Agent 1 now emits an explicit `required_claims` list of concrete differentiators. Agent 2 receives the original brief, positioning, and required claims — not just positioning's output. Agent 3 receives the original brief and the generated copy.

2. **A deterministic verification step runs after copy generation**, checking whether each required_claim is present in the copy and whether any banned/invented terms (discounts, guarantees, promotions not in the brief) appear unsupported. If verification fails, one bounded repair pass is triggered — a single targeted regeneration call, not a retry loop — before the pipeline continues to CTA.

This directly targets both observed failure clusters: Cluster A (differentiators dropped in favor of generic copy — examples 01, 06, 08, 10, 19) via required_claims propagation, and the invented-offer half of Cluster B (examples 02, 05) via the banned-term check. See `diagnosis.md` for the full cluster breakdown.

## Why this first

Of the two failure clusters, Cluster A (information loss) was more common in the dataset and more mechanically fixable — a keyword-presence check is cheap, deterministic, and directly verifiable, unlike a full contradiction-detection system. Fixing the information contract also gives the evaluation harness (`eval_design.md`) something concrete to score, rather than relying entirely on the LLM judge. This is deliberately scoped as one fix, not three separate prompt rewrites, so the before/after numbers below are attributable to a specific, isolable mechanism rather than a general "the prompts got better" claim.

**What this fix does not address:** direct factual inversions (examples 14, 15, 17 — "lush lawns" for a xeriscaping company, "watch the game" for a no-TV bar, "family-friendly" for a 12-seat omakase counter). A keyword check can't catch a contradiction where both the true and false claim are valid English with no shared vocabulary to flag. Catching that reliably requires the LLM-judge layer at evaluation time, and preventing it at generation time is out of scope for this fix.

**A second, unanticipated gap surfaced by the eval run itself:** example 01's fixed output invented a phone number and two customer testimonials not present in the brief. The LLM judge caught this (`factual_grounding: 2/5`), but the weighted aggregate score (0.87) still cleared the 0.80 SHIP threshold — a single bad dimension got averaged away. This is a real gate design flaw, not just a prompt gap: a stricter gate (e.g., any single judge dimension ≤2 forces NO_SHIP regardless of aggregate) is month-one work, not something patched here.

## Before / after

Measured by running `eval_runner.py` against all 20 examples in `eval_set_variantA.jsonl`, scoring both the original pipeline's stored output and the fixed pipeline through the same harness:

| Metric | Baseline (before) | Fixed (after) |
|---|---|---|
| Overall score (avg) | 0.5669 | 0.9648 |
| USP coverage (avg) | 0.4667 | 1.0 |
| Audience coverage (avg) | 0.3843 | 0.9024 |
| Customer-language coverage (avg) | 0.2255 | 0.9875 | 
| LLM judge score (avg) | 0.568 | 0.938 |
| SHIP count (out of 20) | 8 | 20 |
| Harness accuracy vs. human label | 0.9 | — |

Full per-example results, including examples 14/15/17 specifically, are in `reports/evaluation_report.json`. The reviewer can reproduce this by running `python eval_runner.py --input eval_set_variantA.jsonl --output reports/evaluation_report.json` with their own Groq API key set in `.env`.