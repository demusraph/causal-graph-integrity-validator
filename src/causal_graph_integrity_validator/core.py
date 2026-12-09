import numpy as np
from scipy import stats
from typing import Dict, List, Set, Tuple
from .models import CausalGraph

class CausalEngine:
    """
    Core engine for structural validation.
    Implements cycle detection and statistical independence verification.
    """
    
    def __init__(self, graph: CausalGraph):
        self.graph = graph
        self.adj: Dict[str, Set[str]] = {n.id: set() for n in graph.nodes}
        for edge in graph.edges:
            if edge.source in self.adj and edge.target in self.adj:
                self.adj[edge.source].add(edge.target)

    def validate_acyclic(self) -> bool:
        """Kahn's algorithm for cycle detection."""
        in_degree = {n.id: 0 for n in self.graph.nodes}
        for u in self.adj:
            for v in self.adj[u]:
                in_degree[v] += 1
        
        queue = [n for n in in_degree if in_degree[n] == 0]
        visited_count = 0
        
        while queue:
            u = queue.pop(0)
            visited_count += 1
            for v in self.adj[u]:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)
                    
        return visited_count == len(self.graph.nodes)

    def test_conditional_independence(
        self, x: str, y: str, z: List[str], data: Dict[str, np.ndarray], alpha: float = 0.05
    ) -> Tuple[bool, float]:
        """
        Performs a partial correlation test for conditional independence.
        """
        x_vec = data[x]
        y_vec = data[y]
        z_vecs = np.array([data[z_i] for z_i in z]).T if z else None

        if z_vecs is not None:
            beta_x = np.linalg.lstsq(z_vecs, x_vec, rcond=None)[0]
            beta_y = np.linalg.lstsq(z_vecs, y_vec, rcond=None)[0]
            res_x = x_vec - z_vecs @ beta_x
            res_y = y_vec - z_vecs @ beta_y
        else:
            res_x, res_y = x_vec, y_vec

        if np.std(res_x) < 1e-9 or np.std(res_y) < 1e-9:
            return True, 1.0

        corr, _ = stats.pearsonr(res_x, res_y)
        corr = np.clip(corr, -0.999999, 0.999999)
        
        n = len(x_vec)
        k = len(z)
        df = n - k - 3
        z_stat = 0.5 * np.log((1 + corr) / (1 - corr))
        t_stat = z_stat * np.sqrt(df)
        p_val = 2 * (1 - stats.t.cdf(abs(t_stat), df))
        
        return p_val > alpha, float(p_val)