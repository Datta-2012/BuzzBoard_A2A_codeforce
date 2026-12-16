import json

from app.llm import get_llm


CTA_PROMPT = """
        You are Agent 3, Zylo's CTA Agent.

        Create a CTA supported by the ORIGINAL BUSINESS BRIEF and the copy.

        Return ONLY valid JSON:
        {{
        "cta_label": "...",
        "urgency_line": "..."
        }}

        Rules:
        - The CTA must be actionable and relevant to the business.
        - Do not imply online ordering, discounts, promotions, appointments,
        guarantees, or other capabilities unless explicitly supported by the brief.
        - Do not invent facts.
        - If the brief contains a concrete differentiator that can naturally
        strengthen the CTA, use it.
        - Avoid artificial urgency if the brief does not support it.

        Original business brief:
        {brief}

        Copy:
        {copy}
    """


def cta_agent(state):
    llm = get_llm(temperature=0)
    response = llm.invoke(
        CTA_PROMPT.format(
            brief=json.dumps(state["brief"], indent=2, ensure_ascii=False),
            copy=state["copy"],
        )
    )
    content = response.content.strip()
    if content.startswith("```"):
        content = content.replace("```json", "").replace("```", "").strip()
    return {"cta": json.loads(content)}
