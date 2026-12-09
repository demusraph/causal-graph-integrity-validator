import json
import sqlite3
import uuid
from datetime import datetime
from typing import List, Dict, Any
from fastapi import FastAPI, Form

class CausalGraphValidator:
    @staticmethod
    def validate_dag(nodes: List[str], edges: List[tuple[str, str]]) -> Dict[str, Any]:
        adj = {node: [] for node in nodes}
        for u, v in edges:
            if u in adj and v in adj:
                adj[u].append(v)
        
        visited = set()
        path = set()

        def has_cycle(node: str) -> bool:
            visited.add(node)
            path.add(node)
            for neighbor in adj.get(node, []):
                if neighbor not in visited:
                    if has_cycle(neighbor):
                        return True
                elif neighbor in path:
                    return True
            path.remove(node)
            return False

        for node in nodes:
            if node not in visited:
                if has_cycle(node):
                    return {"valid": False, "error": f"Cycle detected involving node: {node}"}
        return {"valid": True, "error": None}

class Database:
    def __init__(self, db_path: str = "validations.db"):
        self.db_path = db_path
        # Use check_same_thread=False for sqlite in-memory concurrency
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._init_db()

    def _init_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS validations (
                id TEXT PRIMARY KEY,
                timestamp TEXT,
                nodes TEXT,
                edges TEXT,
                result TEXT
            )
        """)
        self.conn.commit()

    def save_validation(self, nodes: List[str], edges: List[tuple[str, str]], result: Dict[str, Any]):
        self.conn.execute(
            "INSERT INTO validations VALUES (?, ?, ?, ?, ?)",
            (str(uuid.uuid4()), datetime.now().isoformat(), json.dumps(nodes), json.dumps(edges), json.dumps(result))
        )
        self.conn.commit()

    def get_history(self) -> List[Dict[str, Any]]:
        cursor = self.conn.execute("SELECT * FROM validations")
        return [dict(zip([col[0] for col in cursor.description], row)) for row in cursor.fetchall()]

app = FastAPI(title="Causal Graph Integrity Validator")
db = Database(":memory:")

@app.post("/validate")
async def validate(nodes: str = Form(...), edges: str = Form(...)):
    node_list = [n.strip() for n in nodes.split(",")]
    edge_list = [tuple(e.split(":")) for e in edges.split(",")]
    result = CausalGraphValidator.validate_dag(node_list, edge_list)
    db.save_validation(node_list, edge_list, result)
    return result

@app.get("/")
async def get_history():
    return {"history": db.get_history()}