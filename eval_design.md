# Evaluation Design

The evaluation should measure whether generated content is structurally valid, preserves business-specific information, stays aligned to the intended audience, and avoids unsupported claims. It combines four deterministic metrics with one LLM-as-judge metric, satisfying the requirement for at least one of each kind.

## Metrics

**1. Structural validity — deterministic.** Score 1 if positioning, copy, and CTA are present and have the expected basic fields; otherwise 0. This catches malformed outputs before semantic review, and requires no LLM call.

**2. USP coverage — deterministic.** Split the brief's USP into concrete claims and measure the fraction represented in the generated positioning/copy/CTA. Exact matching is attempted first, followed by a conservative token-overlap approximation for paraphrased claims. This is the single highest-weighted deterministic metric because the dominant original failure mode — seen in examples 01, 06, 08, 10, 19 — is dropping the business's actual differentiators in favor of generic copy.

**3. Audience coverage — deterministic.** Measure whether meaningful terms from the stated audience appear in the generated output. This is a lightweight guardrail, not a complete semantic evaluator — it catches wrong-audience failures like example 19 (targeting homeowners when the brief specifies B2B property managers) without needing an LLM call.

**4. Customer-language coverage — deterministic.** Measure whether useful language from existing customer feedback survives into the output. This is supplementary and lower-weighted because customer language is often legitimately paraphrased rather than dropped.

**5. LLM-as-judge — semantic.** A judge scores brief fidelity, business specificity, audience alignment, factual grounding, and CTA appropriateness from 1–5. The judge is explicitly instructed to penalize invented discounts, promotions, services, capabilities, and contradictions — this is what catches the harder failure cluster (examples 14, 15, 17) where the original pipeline didn't just omit information but actively asserted something false (e.g. "watch the game on big screens" for a bar whose USP is explicitly no televisions). Deterministic keyword checks can't reliably catch an outright factual inversion; this is why the judge metric exists as a separate, required layer rather than an optional add-on.

## Aggregate score and gate

Weights: structural validity 15%, USP coverage 30%, audience coverage 10%, customer-language coverage 5%, LLM judge 40%. The ship threshold is 0.80. The threshold is deliberately high because the output is customer-facing marketing content — a structurally valid but factually weak output should not ship.

These weights are a starting point, not a value tuned by grid search — they encode a judgment call (USP fidelity and judge-caught contradictions matter most; audience and customer-language phrasing matter less) that I'm prepared to defend and adjust given more labeled data.

## Running it

`eval_runner.py` runs both the original pipeline's stored output and the fixed pipeline against this harness for all 20 supplied examples in `eval_set_variantA.jsonl`, and writes a full before/after comparison to `reports/evaluation_report.json`. It reports `harness_accuracy_vs_human_label` — the fraction of examples where the harness's SHIP/NO_SHIP decision on the *original* output matched the human accept/reject label — which is the direct test of whether this harness would have caught the original failures before ship: **[fill in actual value from your completed run]**. The script is resumable: if a run is interrupted, rerunning the same command skips already-completed examples rather than reprocessing them.

One cost tradeoff worth naming: scoring both before and after doubles LLM-judge calls per example. For 20 examples this stays well under the task's $5 budget on Groq's `openai/gpt-oss-120b`, but at production scale this before/after doubling would only run in CI on prompt/model changes, not on every request.

## Before/after evaluation

The same 20 briefs run through both the baseline and the fixed pipeline. The goal is not merely a higher aggregate number — the fix should specifically reduce the diagnosed failure modes (dropped USPs, wrong audience, invented facts, direct contradictions) without introducing new unsupported claims. Per-example results, not just aggregates, are what make this defensible: **[reference specific before/after examples, e.g. 01, 14, 15, from your completed report]**.