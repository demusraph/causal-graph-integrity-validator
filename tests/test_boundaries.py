import unittest
import numpy as np
from causal_graph_integrity_validator.models import CausalGraph, Node, Edge
from causal_graph_integrity_validator.core import CausalEngine
from causal_graph_integrity_validator.web import CausalGraphValidator

class TestCausalGraphBoundaries(unittest.TestCase):
    """Exhaustive boundary testing for causal graph integrity logic."""

    def setUp(self):
        self.nodes = [Node(id="A"), Node(id="B"), Node(id="C")]
        self.data = {
            "A": np.random.normal(0, 1, 100),
            "B": np.random.normal(0, 1, 100),
            "C": np.random.normal(0, 1, 100)
        }

    def test_empty_graph_validation(self):
        """Test validation with zero nodes and zero edges."""
        result = CausalGraphValidator.validate_dag([], [])
        self.assertTrue(result["valid"])

    def test_single_node_graph(self):
        """Test validation with a single node and no edges."""
        result = CausalGraphValidator.validate_dag(["A"], [])
        self.assertTrue(result["valid"])

    def test_self_loop_detection_model(self):
        """Test Pydantic model constraint for self-loops."""
        with self.assertRaises(ValueError):
            CausalGraph(nodes=[Node(id="A")], edges=[Edge(source="A", target="A")])

    def test_cycle_detection_two_nodes(self):
        """Test cycle detection with a simple A->B, B->A cycle."""
        result = CausalGraphValidator.validate_dag(["A", "B"], [("A", "B"), ("B", "A")])
        self.assertFalse(result["valid"])
        self.assertIn("Cycle", result["error"])

    def test_disconnected_graph_validity(self):
        """Test that a disconnected graph is considered valid."""
        result = CausalGraphValidator.validate_dag(["A", "B", "C"], [("A", "B")])
        self.assertTrue(result["valid"])

    def test_conditional_independence_zero_variance(self):
        """Test independence test with zero variance data (edge case)."""
        engine = CausalEngine(CausalGraph(nodes=self.nodes, edges=[]))
        data = {
            "A": np.zeros(100),
            "B": np.zeros(100),
            "C": np.zeros(100)
        }
        # Should not raise exception, return tuple
        is_indep, p_val = engine.test_conditional_independence("A", "B", ["C"], data)
        self.assertIsInstance(is_indep, bool)

    def test_identical_data_correlation(self):
        """Test independence test where X == Y (perfect correlation)."""
        engine = CausalEngine(CausalGraph(nodes=self.nodes, edges=[]))
        data = {
            "A": np.linspace(0, 1, 100),
            "B": np.linspace(0, 1, 100),
            "C": np.random.normal(0, 1, 100)
        }
        is_indep, p_val = engine.test_conditional_independence("A", "B", [], data)
        # Perfect correlation should result in p_val near 0
        self.assertFalse(is_indep)

    def test_negative_weight_edge(self):
        """Test that negative weights are accepted by the model."""
        edge = Edge(source="A", target="B", weight=-1.5)
        self.assertEqual(edge.weight, -1.5)

    def test_large_graph_cycle_detection(self):
        """Test cycle detection in a linear chain (no cycle)."""
        nodes = [f"N{i}" for i in range(10)]
        edges = [(f"N{i}", f"N{i+1}") for i in range(9)]
        result = CausalGraphValidator.validate_dag(nodes, edges)
        self.assertTrue(result["valid"])

    def test_invalid_node_reference(self):
        """Test behavior when edges reference non-existent nodes."""
        # The validator should handle this gracefully by ignoring or failing
        result = CausalGraphValidator.validate_dag(["A"], [("A", "B")])
        # Based on implementation, it filters edges where nodes don't exist
        self.assertTrue(result["valid"])

if __name__ == "__main__":
    unittest.main()