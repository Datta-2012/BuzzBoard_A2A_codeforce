from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from app.llm import get_llm

@tool
def generate_code(requirements: str) -> str:
    return f"// Code generated for: {requirements}"

@tool
def validate_code(code: str) -> str:
    return f"Validation result: Code looks good ✅"

def get_autonomous_agent():
    llm = get_llm()
    return create_react_agent(
        model=llm,
        tools=[generate_code, validate_code],
        name="autonomous_agent",
        prompt="""You are an autonomous agent.
        - Decide whether to generate or validate code based on user input
        - Think step by step before acting
        - Return clean, structured outputs"""
    )

# Usage
agent = get_autonomous_agent()
result = agent.invoke({"messages": ["Please generate a Python function for factorial"]})
