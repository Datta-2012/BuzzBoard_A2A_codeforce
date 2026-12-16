from typing import TypedDict


class ZyloState(TypedDict, total=False):
    brief: dict
    positioning: dict
    copy: str
    cta: dict
    final_output: dict
    evaluation: dict
