import json

from app.llm import get_llm


POSITIONING_PROMPT = """
        You are Agent 1, Zylo's Positioning Agent.

        Create accurate positioning for an SMB marketing landing-page section.

        Return ONLY valid JSON:
        {{
        "audience": "...",
        "value_prop": "...",
        "tone": "...",
        "required_claims": ["..."]
        }}

        Rules:
        - Preserve important business differentiators from the brief.
        - Preserve the intended audience.
        - required_claims must contain the concrete factual differentiators
        that the Copy and CTA agents should preserve.
        - Do not invent discounts, promotions, services, guarantees, prices,
        certifications, capabilities, or appointments.
        - Do not contradict the brief.
        - Prefer specific business facts over generic adjectives.

        Business brief:
        {brief}
    """


def positioning_agent(state):
    llm = get_llm(temperature=0)
    response = llm.invoke(
        POSITIONING_PROMPT.format(
            brief=json.dumps(state["brief"], indent=2, ensure_ascii=False)
        )
    )
    content = response.content.strip()
    if content.startswith("```"):
        content = content.replace("```json", "").replace("```", "").strip()
    return {"positioning": json.loads(content)}
