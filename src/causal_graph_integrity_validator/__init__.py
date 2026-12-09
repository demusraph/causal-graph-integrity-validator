"""
Causal Graph Integrity Validator (CGIV)
A robust engine for validating DAG structural assumptions against empirical data.
"""

__version__ = "0.1.0"

from .models import CausalGraph, Edge, Node
from .core import CausalEngine

__all__ = ["CausalGraph", "Edge", "Node", "CausalEngine"]