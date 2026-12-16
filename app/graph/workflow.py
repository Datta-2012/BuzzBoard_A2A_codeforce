from langgraph.graph import StateGraph, START, END

from app.agents.positioning import positioning_agent
from app.agents.copy import copy_agent
from app.agents.cta import cta_agent
from app.evaluation.evaluator import evaluate_output
from app.graph.state import ZyloState


def assemble_output(state):
    return {
        "final_output": {
            "positioning": state["positioning"],
            "copy": state["copy"],
            "cta": state["cta"],
        }
    }


def evaluation_node(state):
    evaluation = evaluate_output(
        brief=state["brief"],
        output=state["final_output"],
        use_llm_judge=True,
    )
    return {"evaluation": evaluation}



def build_graph():
    graph = StateGraph(ZyloState)

    graph.add_node("positioning_agent", positioning_agent)
    graph.add_node("copy_agent", copy_agent)
    graph.add_node("cta_agent", cta_agent)
    graph.add_node("assemble", assemble_output)
    # graph.add_node("evaluation", evaluation_node)
    graph.add_node("evaluate_output", evaluation_node)

    graph.add_edge(START, "positioning_agent")
    graph.add_edge("positioning_agent", "copy_agent")
    graph.add_edge("copy_agent", "cta_agent")
    graph.add_edge("cta_agent", "assemble")
    graph.add_edge("assemble", "evaluate_output")
    graph.add_edge("evaluate_output", END)

    return graph.compile()


zylo_graph = build_graph()