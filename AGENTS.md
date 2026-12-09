# AGENTS.md: Causal Graph Integrity Validator

## 1. Project Overview & Core Mission
The **Causal Graph Integrity Validator (CGIV)** is a high-performance engine designed to verify the structural and logical consistency of Directed Acyclic Graphs (DAGs) representing causal models. 
**Mission:** Ensure zero-violation causal inference pipelines by enforcing strict topological ordering, cycle detection, and variable-type consistency across heterogeneous data schemas.

## 2. Local PowerShell Commands
All operations must be executed from the project root.

*   **Setup:** `python -m venv .venv && .\.venv\Scripts\Activate.ps1 && pip install -r requirements.txt`
*   **Test:** `pytest tests/ --cov=src --cov-report=term-missing --strict-markers`
*   **Run:** `python -m src.cli --input ./data/graph_schema.json --validate`
*   **Lint:** `mypy src/ --strict && flake8 src/ --max-line-length=88 && black --check src/`

## 3. Engineering Invariants
*   **Zero-Placeholder Mandate:** No `TODO`, `FIXME`, or `// Placeholder` comments are permitted in production code. If a feature is incomplete, the code must raise `NotImplementedError` with a tracking issue reference.
*   **Typing Strictness:** Every function signature must include PEP 484 type hints. Use `typing.Protocol` for dependency injection and `Final` for immutable constants. No `Any` types allowed without explicit justification in a comment.
*   **Line Endings:** Enforce `LF` (Line Feed) for all repository files. Agents must verify `git config core.autocrlf input` is active.
*   **Modularity:** Logic must be decoupled into `core/` (graph algorithms), `io/` (schema parsing), and `validation/` (integrity rules). No circular imports allowed.

## 4. Self-Healing & Error Recovery Protocol
When a test fails or a runtime exception occurs, agents must follow this recursive resolution loop:

1.  **Traceback Analysis:** Extract the stack trace. Identify the frame where the causal graph state diverged from the expected topological invariant.
2.  **State Inspection:** If the error is non-deterministic, inject `logging.debug` statements to capture the graph adjacency matrix state before the failure point.
3.  **Hypothesis Generation:** Propose a fix based on the specific invariant violated (e.g., "Cycle detected in node X").
4.  **Verification:** 
    *   Apply fix.
    *   Run `pytest` on the specific failing module.
    *   Run `mypy` to ensure the fix did not break type safety.
5.  **Regression:** If the fix passes, execute the full test suite to ensure no side effects on graph traversal logic.

## 5. Definition of Done (DoD) Quality Gate
A task is considered complete only when the following criteria are met:

*   **Coverage:** 100% branch coverage for new logic.
*   **Static Analysis:** Zero `mypy` errors under `--strict` and zero `flake8` violations.
*   **Documentation:** All public methods and classes possess Google-style docstrings, including `Args`, `Returns`, and `Raises` sections.
*   **Performance:** Graph validation for a 10,000-node DAG must complete in < 500ms on standard CI hardware.
*   **Integrity:** The `main` branch remains deployable; all changes are merged via PRs that pass the automated CI pipeline.
*   **Cleanup:** All temporary test artifacts and debug logs are purged.