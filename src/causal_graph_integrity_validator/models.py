from typing import List, Dict, Optional
from pydantic import BaseModel, Field, field_validator

class Node(BaseModel):
    id: str
    label: str = ""
    metadata: Dict[str, str] = Field(default_factory=dict)

class Edge(BaseModel):
    source: str
    target: str
    weight: float = 1.0

class CausalGraph(BaseModel):
    nodes: List[Node]
    edges: List[Edge]
    version: str = "1.0.0"

    @field_validator("edges")
    @classmethod
    def check_no_self_loops(cls, v: List[Edge]) -> List[Edge]:
        for edge in v:
            if edge.source == edge.target:
                raise ValueError(f"Self-loop detected at node {edge.source}")
        return v