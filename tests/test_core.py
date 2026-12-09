import unittest
import numpy as np
from typing import List
from causal_graph_integrity_validator.models import Node, Edge, CausalGraph
from causal_graph_integrity_validator.core import CausalEngine

class TestCausalEngine(unittest.TestCase):
    def setUp(self):
        self.nodes = [Node(id="X"), Node(id="Y"), Node(id="Z")]

    def test_acyclic_graph_validation(self):
        """Test that a simple DAG returns True for acyclic check."""
        edges = [Edge(source="X", target="Y"), Edge(source="Y", target="Z")]
        graph = CausalGraph(nodes=self.nodes, edges=edges)
        engine = CausalEngine(graph)
        self.assertTrue(engine.validate_acyclic())

    def test_cyclic_graph_validation(self):
        """Test that a graph with a cycle returns False."""
        edges = [Edge(source="X", target="Y"), Edge(source="Y", target="Z"), Edge(source="Z", target="X")]
        graph = CausalGraph(nodes=self.nodes, edges=edges)
        engine = CausalEngine(graph)
        self.assertFalse(engine.validate_acyclic())

    def test_self_loop_validation_model(self):
        """Test that Pydantic model raises ValueError on self-loops."""
        with self.assertRaises(ValueError):
            CausalGraph(nodes=self.nodes, edges=[Edge(source="X", target="X")])

    def test_conditional_independence_perfect_correlation(self):
        """Test independence test with perfectly correlated variables."""
        data = {
            "X": np.array([1.0, 2.0, 3.0, 4.0, 5.0]),
            "Y": np.array([1.0, 2.0, 3.0, 4.0, 5.0]),
            "Z": np.array([0.0, 0.0, 0.0, 0.0, 0.0])
        }
        graph = CausalGraph(nodes=self.nodes, edges=[])
        engine = CausalEngine(graph)
        is_independent, p_val = engine.test_conditional_independence("X", "Y", [], data)
        self.assertFalse(is_independent)
        self.assertLess(p_val, 0.05)

    def test_conditional_independence_uncorrelated(self):
        """Test independence test with random noise."""
        np.random.seed(42)
        data = {
            "X": np.random.normal(0, 1, 100),
            "Y": np.random.normal(0, 1, 100),
            "Z": np.random.normal(0, 1, 100)
        }
        graph = CausalGraph(nodes=self.nodes, edges=[])
        engine = CausalEngine(graph)
        is_independent, p_val = engine.test_conditional_independence("X", "Y", [], data)
        self.assertTrue(is_independent)
        self.assertGreater(p_val, 0.05)

    def test_conditional_independence_with_collider(self):
        """Test that X and Y are independent given Z (the collider)."""
        np.random.seed(42)
        x = np.random.normal(0, 1, 200)
        y = np.random.normal(0, 1, 200)
        z = x + y + np.random.normal(0, 0.1, 200)
        data = {"X": x, "Y": y, "Z": z}
        graph = CausalGraph(nodes=self.nodes, edges=[])
        engine = CausalEngine(graph)
        # X and Y are independent marginally, but dependent given Z
        is_independent, _ = engine.test_conditional_independence("X", "Y", ["Z"], data)
        self.assertFalse(is_independent)

    def test_engine_initialization(self):
        """Verify adjacency list construction."""
        edges = [Edge(source="X", target="Y")]
        graph = CausalGraph(nodes=self.nodes, edges=edges)
        engine = CausalEngine(graph)
        self.assertIn("Y", engine.adj["X"])
        self.assertEqual(len(engine.adj["Y"]), 0)

    def test_empty_graph_acyclic(self):
        """Test that an empty graph is considered acyclic."""
        graph = CausalGraph(nodes=[], edges=[])
        engine = CausalEngine(graph)
        self.assertTrue(engine.validate_acyclic())

    def test_disconnected_graph_acyclic(self):
        """Test that a disconnected graph is handled correctly."""
        nodes = [Node(id="A"), Node(id="B"), Node(id="C"), Node(id="D")]
        edges = [Edge(source="A", target="B"), Edge(source="C", target="D")]
        graph = CausalGraph(nodes=nodes, edges=edges)
        engine = CausalEngine(graph)
        self.assertTrue(engine.validate_acyclic())

    def test_complex_dag_structure(self):
        """Test a more complex DAG structure."""
        nodes = [Node(id=str(i)) for i in range(5)]
        edges = [
            Edge(source="0", target="1"),
            Edge(source="0", target="2"),
            Edge(source="1", target="3"),
            Edge(source="2", target="3"),
            Edge(source="3", target="4")
        ]
        graph = CausalGraph(nodes=nodes, edges=edges)
        engine = CausalEngine(graph)
        self.assertTrue(engine.validate_acyclic())

if __name__ == "__main__":
    unittest.main()