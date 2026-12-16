# Diagnosis

## Executive summary

The 20 examples reveal two distinct failure clusters, not one. **Cluster A — information loss**: the pipeline drops the business's actual differentiators in favor of generic language (examples 01, 06, 08, 10, 19). **Cluster B — factual contradiction**: the pipeline doesn't just omit information, it actively asserts something false or invents unsupported offers (examples 02, 05, 14, 15, 17). A third, smaller issue is schema drift (example 13). These are different failure modes with different root causes, and treating them as one problem is why a single prompt tweak wouldn't be enough — the fix implemented here addresses both, but more reliably for Cluster A than Cluster B (see "What the fix doesn't catch" below).

## Cluster A — information loss

Example 01 is the clearest case. The brief contains three strong differentiators: family ownership, support for all major insurance carriers, and 48-hour estimates. The original positioning output reduces this to generic "quality repair services," and the resulting copy is generic enough to describe almost any auto shop — the human reviewer's note says exactly this. The same pattern repeats in example 06 (custom saddle fitting and on-site tack repair — the business's actual USP — dropped in favor of "premium equestrian equipment"), example 08 (H-1B/green card specialization and flat-fee pricing dropped, replaced with a generic "free consultation" that isn't even supported by the brief), example 10 (trauma-informed and sliding-scale pricing — the differentiating USPs — dropped, replaced with copy that creates false scarcity contradicting the business's accessibility focus), and example 19 (wrong audience entirely — targeting homeowners when the brief specifies B2B property managers, missing bilingual crews and the 3-strike guarantee).

This traces to Agent 1. Positioning is where required_claims either does or doesn't get populated with concrete facts; once positioning genericizes, copy and CTA have nothing specific to preserve downstream.

## Cluster B — factual contradiction

This is the more serious cluster because the model isn't omitting information, it's asserting the opposite of what's true. Example 14: a Phoenix desert xeriscaping company (USP: drought-tolerant, water-saving design) gets copy describing "lush lawns" — the direct opposite of the business. Example 15: a cocktail bar whose explicit USP is "no televisions" gets copy inviting customers to "watch the game on big screens." Example 17: a 12-seat omakase counter with a Ginza-trained chef gets described as a family-friendly restaurant with "all-you-can-eat lunch specials." Example 02 combines both clusters — "baked fresh every day" contradicts the brief's weekend-only pickup, and a 20%-off promotion is invented outright.

This traces primarily to Agent 2 (copy), which is where the actual prose gets generated, though it's a genuine instruction-following failure rather than a missing-instruction problem — the original prompts already asked the model not to invent facts.

## Schema drift

Example 13: Agent 1's output included an extra `amenities` field outside the defined positioning schema. Non-blocking in this instance only because nothing downstream validated the schema — a latent bug the original pipeline had no mechanism to catch.

## What the current pipeline gets right

Example 03 shows the architecture isn't fundamentally broken — it preserves all major differentiators (30 years in practice, same-day emergency appointments, bilingual care, gentle kid-friendly positioning) with no fabrication. Examples 04, 07, 09, 11, 12, 16, 18, 20 (8 of the 20) were also accepted with no rewrite needed. The three-stage decomposition itself — positioning establishes the message, copy turns it into prose, CTA converts it to action — is sound. The problem is inconsistency and the absence of any check that catches it before shipping, not the basic architecture.

## Highest-leverage first fix

The fix implemented here has two parts, deliberately scoped as one change: (1) Agent 1 explicitly produces `required_claims`, and the original brief is passed as authoritative context through every downstream agent rather than only the previous agent's output; (2) a verification step after the copy stage checks, deterministically, whether required claims survived and whether banned/invented terms (discounts, guarantees, etc.) appear unsupported by the brief, triggering one bounded repair pass on failure. This directly targets Cluster A (via required_claims propagation) and the invented-offer half of Cluster B (via the banned-term check), without adding new agents or restructuring the pipeline.

**What this fix doesn't catch:** outright factual inversions like examples 14, 15, and 17 — a keyword-presence check can't detect that "lush lawns" contradicts "xeriscaping," since both are valid English phrases with no shared vocabulary to flag. Catching that class of error reliably requires the LLM-judge layer in the evaluation harness (see `eval_design.md`), not the deterministic verify step — and even the judge is a detection mechanism, not a prevention mechanism, at runtime. This is the honest limit of a first fix and the natural next priority (see `handoff.md`).