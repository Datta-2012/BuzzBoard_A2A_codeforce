import json
import os

from app.evaluation.deterministic import (
    structural_validity,
    usp_coverage,
    audience_coverage,
    customer_language_coverage,
)
from app.llm import get_llm


JUDGE_PROMPT = """
        You are the quality evaluator for Zylo, an SMB marketing content pipeline.

        Evaluate the generated output against the original brief.

        Score each dimension from 1 to 5:
        - brief_fidelity
        - business_specificity
        - audience_alignment
        - factual_grounding
        - cta_appropriateness

        Penalize:
        - invented facts
        - invented discounts/promotions
        - unsupported services or capabilities
        - contradictions
        - generic copy
        - CTA implications not supported by the brief

        Return ONLY JSON:
        {{
        "brief_fidelity": 1,
        "business_specificity": 1,
        "audience_alignment": 1,
        "factual_grounding": 1,
        "cta_appropriateness": 1,
        "reason": "short explanation"
        }}

        Original brief:
        {brief}

        Generated output:
        {output}
    """


def llm_judge(brief, output):
    llm = get_llm(temperature=0)
    response = llm.invoke(
        JUDGE_PROMPT.format(
            brief=json.dumps(brief, indent=2, ensure_ascii=False),
            output=json.dumps(output, indent=2, ensure_ascii=False),
        )
    )
    content = response.content.strip()
    if content.startswith("```"):
        content = content.replace("```json", "").replace("```", "").strip()
    return json.loads(content)


def evaluate_output(brief, output, use_llm_judge=True):
    structural = structural_validity(output)
    usp = usp_coverage(brief, output)
    audience = audience_coverage(brief, output)
    customer = customer_language_coverage(brief, output)

    judge = None
    judge_score = None

    if use_llm_judge:
        judge = llm_judge(brief, output)
        judge_score = sum(
            judge[k]
            for k in [
                "brief_fidelity",
                "business_specificity",
                "audience_alignment",
                "factual_grounding",
                "cta_appropriateness",
            ]
        ) / 25.0

    # Prototype weights. Document/tune these against the supplied 20 examples.
    overall = (
        0.15 * structural
        + 0.30 * usp
        + 0.10 * audience
        + 0.05 * customer
        + (0.40 * judge_score if judge_score is not None else 0.0)
    )

    decision = "SHIP" if overall >= 0.80 else "NO_SHIP"

    return {
        "metrics": {
            "structural_validity": round(structural, 4),
            "usp_coverage": round(usp, 4),
            "audience_coverage": round(audience, 4),
            "customer_language_coverage": round(customer, 4),
            "llm_judge_score": (
                round(judge_score, 4) if judge_score is not None else None
            ),
            "overall_score": round(overall, 4),
        },
        "llm_judge": judge,
        "decision": decision,
    }
