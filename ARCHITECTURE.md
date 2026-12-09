# ARCHITECTURE.md: Causal Graph Integrity Validator (CGIV)

## 1. High-Level System Topology

CGIV operates as an asynchronous validation engine that decouples graph ingestion from statistical inference. The system maintains a dual-state architecture: the **Structural State** (DAG representation) and the **Empirical State** (Data distribution snapshots).

```mermaid
graph TD
    subgraph Ingestion_Layer
        API[FastAPI Interface] --> Parser[DAG Parser/Validator]
        Parser --> Schema[Pydantic v2 Models]
    end

    subgraph Core_Engine
        Schema --> Store[(SQLite/SQLAlchemy)]
        Store --> Engine[Causal Inference Engine]
        Engine --> DSep[d-separation Oracle]
        Engine --> Constraint[Structural Constraint Solver]
    end

    subgraph Presentation_Layer
        Engine --> Dashboard[Tailwind/HTMX Dashboard]
        Dashboard --> API
    end

    subgraph Validation_Pipeline
        DSep --> Stats[Data Distribution Profiler]
        Stats --> Engine
    end
```

## 2. Tech Stack Rationale

*   **Python 3.11+**: Utilizes `TaskGroup` for structured concurrency and `Self` type hints for fluent API design.
*   **Pydantic v2**: Core validation layer. Leverages Rust-based core for high-throughput schema enforcement on incoming DAG JSON payloads.
*   **FastAPI**: Chosen for native `asyncio` support and automatic OpenAPI schema generation, critical for integrating with external data pipelines.
*   **SQLite (with APSW)**: Chosen for local-first, ACID-compliant state persistence. APSW provides lower-level control than standard `sqlite3` for complex recursive queries required by graph traversal.
*   **Tailwind CSS + HTMX**: Eliminates heavy JS frameworks. HTMX allows for reactive dashboard updates via server-side rendered fragments, keeping the frontend footprint near zero.
*   **NetworkX**: The backbone for graph traversal and topological sorting.

## 3. Module & Directory Layout

```text
cgiv/
├── core/
│   ├── engine.py        # Causal inference logic & d-separation
│   ├── graph.py         # NetworkX wrappers & structural validation
│   └── stats.py         # Distribution drift detection
├── api/
│   ├── routes.py        # FastAPI endpoints
│   └── schemas.py       # Pydantic v2 models
├── db/
│   ├── models.py        # SQLAlchemy/SQLModel definitions
│   └── repository.py    # Data access layer
├── ui/
│   ├── templates/       # Jinja2 templates
│   └── static/          # Tailwind-compiled CSS
├── tests/               # Pytest suite (unit/integration)
└── main.py              # Application entry point
```

## 4. Data Flow & Component Interaction

1.  **Ingestion**: User submits a DAG via JSON. `schemas.py` enforces structural integrity (e.g., no cycles, directed edges only).
2.  **Persistence**: The graph is serialized into the SQLite store. Nodes and edges are indexed to allow $O(1)$ lookup for adjacency checks.
3.  **Validation Trigger**: Upon data ingestion (or manual trigger), the `Engine` pulls the current DAG and the corresponding empirical data distribution.
4.  **d-separation Test**: The `d-separation Oracle` traverses the DAG to identify conditional independence constraints.
5.  **Verification**: The `Stats` module performs a Chi-squared or G-test on the empirical data. If the data violates the conditional independence implied by the DAG, a `ConstraintViolation` event is raised.
6.  **Reporting**: The UI polls the `Engine` status; if a violation occurs, the dashboard highlights the specific edge/path responsible for the statistical discrepancy.

## 5. Security & Boundary Isolation

*   **Input Sanitization**: All graph inputs are strictly validated against Pydantic models. Recursive graph definitions are depth-limited to prevent stack overflow attacks during traversal.
*   **Execution Isolation**: The `Engine` operates in a read-only mode regarding the DAG structure during validation. Structural modifications require a separate, authenticated `POST` request.
*   **Dependency Pinning**: All dependencies are strictly pinned via `requirements.txt` with hash verification to prevent supply-chain injection.
*   **Database Security**: SQLite file permissions are restricted to the service user. The `repository.py` layer uses parameterized queries exclusively to prevent SQL injection.
*   **CORS/CSRF**: FastAPI middleware enforces strict CORS policies, and HTMX requests are protected via CSRF tokens injected into the Jinja2 templates.