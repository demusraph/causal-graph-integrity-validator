# PRD: Causal Graph Integrity Validator (CGIV)

## 1. Executive Summary & Problem-Solution Fit
The **Causal Graph Integrity Validator (CGIV)** is a structural validation engine designed to bridge the gap between theoretical causal DAGs and empirical data distributions. In production causal inference, silent failures—such as the introduction of unobserved confounders or latent cycles—lead to biased treatment effect estimations (ATE/CATE). CGIV provides a programmatic contract for DAG validity, ensuring that the structural assumptions encoded in a graph are statistically supported by the underlying data.

## 2. Target Personas & Core User Stories
*   **Causal Data Scientist:** "As a researcher, I want to validate my DAG against incoming production data so that I can detect structural drift before it invalidates my treatment effect estimates."
*   **ML Infrastructure Engineer:** "As an engineer, I want to integrate CGIV into our CI/CD pipeline so that causal models with invalid d-separation properties are blocked from deployment."
*   **Data Auditor:** "As an auditor, I want to access an immutable log of graph versions and validation results so that I can maintain compliance and reproducibility in causal decision-making."

## 3. MoSCoW Feature Matrix

| Priority | Feature | Description |
| :--- | :--- | :--- |
| **P0** | **Structural Validator** | Cycle detection (Kahn’s algorithm) and DAG verification. |
| **P0** | **Statistical Engine** | Partial correlation-based d-separation testing (Fisher-Z transform). |
| **P0** | **Persistence Layer** | SQLite-backed audit logging of DAG schemas and test results. |
| **P1** | **Drift Detection** | Automated triggers for re-validation when data distribution shifts exceed thresholds. |
| **P1** | **CLI/SDK** | Python SDK for programmatic integration into existing DAG frameworks (e.g., NetworkX, DoWhy). |
| **P1** | **Reporting** | JSON/Markdown export of structural violations and failed independence tests. |
| **P2** | **Interactive UI** | Streamlit-based dashboard for visualizing graph violations and suggesting edge removals. |
| **P2** | **Heuristic Solver** | Automated suggestion engine for latent confounder insertion based on residual correlations. |

## 4. Non-Functional Requirements
*   **Latency (p95):** Validation of a 50-node DAG against 100k rows must complete in < 200ms.
*   **Memory Footprint:** Must operate within a 512MB heap limit; streaming data processing required for large datasets.
*   **Offline-Readiness:** The engine must be fully functional in air-gapped environments; no external API dependencies for statistical tests.
*   **Extensibility:** Modular design allowing for custom statistical test implementations (e.g., Kernel-based Conditional Independence tests).
*   **Type Safety:** 100% strict type hinting (Python 3.11+) with `mypy` enforcement in CI.

## 5. Quantitative Success Metrics & KPIs
*   **Structural Integrity Coverage:** % of production DAGs with active validation hooks.
*   **False Negative Rate:** Rate of undetected cycles or collider bias in validated graphs (Target: < 0.1%).
*   **Validation Throughput:** Number of graphs validated per minute per CPU core.
*   **Mean Time to Detection (MTTD):** Time elapsed between data distribution shift and structural violation alert (Target: < 5 minutes).
*   **Auditability:** 100% of graph modifications must be traceable to a specific user or automated process via the SQLite audit log.