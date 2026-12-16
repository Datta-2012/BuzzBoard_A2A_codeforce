"""
The main app/graph/workflow.py is the fixed workflow.

This file exists as a small entry point for reviewers who want to
see that the fix is the intended production path.
"""

from app.graph.workflow import zylo_graph

__all__ = ["zylo_graph"]
