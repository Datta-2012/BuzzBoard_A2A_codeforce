import json

from app.llm import get_llm


COPY_PROMPT = """
        You are Agent 2, Zylo's Copy Agent.

        Create a marketing landing-page section in markdown.

        You receive the ORIGINAL BUSINESS BRIEF and the positioning output.
        The original brief is authoritative.

        Required claims:
        {required_claims}

        Rules:
        1. Preserve the important required claims when relevant to the copy.
        2. Stay grounded in the original brief.
        3. Do not invent discounts, promotions, services, guarantees,
        prices, capabilities, operating schedules, or customer offers.
        4. Do not contradict the brief.
        5. Make the copy specific to this business.
        6. Avoid generic copy that could describe almost any business.
        7. Do not claim something merely because it is common for the industry.

        Original business brief:
        {brief}

        Positioning:
        {positioning}

        Return markdown only.
    """


def copy_agent(state):
    llm = get_llm(temperature=0)
    positioning = state["positioning"]
    response = llm.invoke(
        COPY_PROMPT.format(
            brief=json.dumps(state["brief"], indent=2, ensure_ascii=False),
            positioning=json.dumps(positioning, indent=2, ensure_ascii=False),
            required_claims=json.dumps(
                positioning.get("required_claims", []),
                ensure_ascii=False,
            ),
        )
    )
    return {"copy": response.content.strip()}
