# KavachAI — End-to-End System Workflows Guide
## Sovereign Industrial Agentic AI Workbench

---

## 1. Executive Summary & Core Principles

**KavachAI** is an on-premise, sovereign industrial agentic AI workbench designed for refinery and plant engineers. It replaces tedious manual document digging with an **orchestrated team of specialist agents** that work over confidential on-premise plant records, drawings, and time-series sensor data.

Unlike generic chatbots that guess or hallucinate answers, KavachAI enforces **three strict architectural principles**:

1. **The LLM Never Does Arithmetic:** All statistics, averages, and trend percentages are computed deterministically in Python (`pandas`). The LLM only quotes verified calculations.
2. **The LLM Never Sees Raw Documents:** The synthesis agent only receives a structured `EvidenceBundle` compiled from specialized retriever agents.
3. **Zero Unverified Claims:** A dedicated Verification Agent cross-checks every single statement against raw citations. If no evidence supports the claims, the system triggers an amber **"Insufficient Evidence"** advisory instead of hallucinating.

---

## 2. System Workflow Map

```
  ┌────────────────────────────────────────────────────────────────────────┐
  │                    WORKFLOW A: Corpus Ingestion                        │
  │   PDFs / DOCX ──► Text Chunks ──► Embeddings ──► ChromaDB Vector DB    │
  │   CSVs / XLSX ──► Time-Series Schema ──► SQL Tabular Store             │
  │   P&IDs       ──► Topological Nodes ──► NetworkX Graph Store           │
  │   All Files   ──► Raw Copies ──► Object Store (Source Viewer)          │
  └────────────────────────────────────────────────────────────────────────┘
                                      │
                         (Ingested Plant Knowledge)
                                      │
                                      ▼
  ┌────────────────────────────────────────────────────────────────────────┐
  │              WORKFLOW B: Investigation Query (Core Flow)               │
  │                                                                        │
  │  [User Query] ──► [Planner Agent]                                      │
  │                         │                                              │
  │         ┌───────────────┴───────────────┐                              │
  │     [In Scope]                     [Out of Scope]                      │
  │         │                               │                              │
  │         ▼                               ▼                              │
  │   Parallel Agents:             [WORKFLOW E: Refusal]                   │
  │   - Document Agent (Text)      "Insufficient Evidence"                 │
  │   - Data Agent (Pandas Trends)                                         │
  │   - Vision Agent (P&ID Graph)                                          │
  │   - RAG Agent (Spec Limits)                                            │
  │         │                                                              │
  │         ▼                                                              │
  │   [EvidenceBundle] ──► [Synthesis Agent] ──► [Verification Agent]      │
  │                                                      │                 │
  │                                       ┌──────────────┴──────────────┐  │
  │                                   [Verified]                   [0 Verified]
  │                                       │                             │  │
  │                                       ▼                             ▼  │
  │                                [Final Report]             [WORKFLOW E] │
  │                                       │                                │
  │                        ┌──────────────┴──────────────┐                 │
  │                        ▼                             ▼                 │
  │              [WORKFLOW C: PDF Export]     [Source Viewer Drawer]       │
  └────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
  ┌────────────────────────────────────────────────────────────────────────┐
  │                  WORKFLOW D: Immutable Audit Logging                   │
  │   Step 1: Write on creation (User, Query, Dept, Timestamp)             │
  │   Step 2: Append on resolution (Agents, Verdict, Confidence Score)     │
  │   Immutable: No DELETE or PATCH endpoints exist by design.             │
  └────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Detailed Workflow Walkthroughs

### Workflow A: Document & Corpus Ingestion Pipeline
* **Purpose:** Convert unstructured manuals, structured sensor data, and engineering drawings into high-speed searchable formats while guaranteeing original document traceability.
* **Code Reference:** [`knowledge_base.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/routers/knowledge_base.py), [`extract.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/ingestion/extract.py), [`chunk.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/ingestion/chunk.py), [`embed.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/ingestion/embed.py), [`tabular.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/ingestion/tabular.py)

```
 Admin uploads file via POST /api/v1/knowledge-base/documents
                          │
                          ▼
            Save raw copy in Object Store
       (Preserves original file for Source Viewer)
                          │
         ┌────────────────┼────────────────┐
         ▼                ▼                ▼
    Text / PDF       CSV / Excel      P&ID Drawings
    (PyMuPDF)         (Pandas)         (NetworkX)
         │                │                │
   Extract text      Parse tabular     Construct
  Preserve pages        columns        equipment
         │                │           connections
   Chunk text             │                │
  (~500 tokens)           │                │
         │                │                │
    Tag metadata          │                │
  (equip, dept)           │                │
         │                │                │
   Local vector           │                │
    embeddings            ▼                ▼
         │            Store in         Store in
         ▼           Structured          Graph
     Store in        Time-Series         Store
     ChromaDB           Store
```

1. **Raw Storage & Immutability:** Any incoming document is stored directly in the local object store under an addressable `source_id`.
2. **Text Processing (PyMuPDF):** Extracts text while keeping track of exact page numbers and section headers. Text is sliced into overlapping ~500-token chunks (with 100-token overlaps to preserve contextual continuity).
3. **Metadata Enrichment:** Each chunk is tagged with `source_id`, `filename`, `page_number`, `equipment_ids` (e.g., `P-102`), and `department_scope`.
4. **Local Embeddings & Vector Storage:** Chunks are vectorized using a local embedding model and stored in ChromaDB for sub-second similarity search.
5. **Structured Telemetry (CSVs/XLSX):** Plant metrics (vibration, temperature, pressure) are parsed into standardized SQL tables with indexed `(equipment_id, metric, timestamp)` columns.
6. **P&ID Drawings:** Diagrams are indexed into a NetworkX topological graph representing pipes and physical connections between tanks, pumps, and valves.

---

### Workflow B: Investigation Query (Core Multi-Agent Flow)
* **Purpose:** Takes a natural language query, coordinates specialist agents in parallel, synthesizes verified conclusions, and streams live progress via Server-Sent Events (SSE).
* **Code Reference:** [`investigations.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/routers/investigations.py), [`investigation.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/orchestrator/investigation.py), [`planner.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/agents/planner.py), [`data_agent.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/agents/data_agent.py), [`synthesis.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/agents/synthesis.py), [`verification.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/agents/verification.py)

```
                   User asks query in Workspace UI
                                  │
                                  ▼
                   POST /api/v1/investigations
                                  │
                                  ▼
                        [Planner Agent]
                Checks scope against plant corpus
                                  │
                   ┌──────────────┴──────────────┐
                   │                             │
              [In-Scope]                   [Out-of-Scope]
                   │                             │
                   │                             ▼
                   │                  Workflow E triggered:
                   │                  "insufficient_evidence"
                   ▼
        Decompose into sub-tasks
        Dispatch in parallel
                   │
  ┌────────────────┼────────────────┬────────────────┐
  ▼                ▼                ▼                ▼
[Document]      [Data]          [Vision]          [RAG]
Text retrieval  Pandas trends   P&ID topology    Threshold limits
ChromaDB        No LLM math     NetworkX Graph   Operating manuals
  │                │                │                │
  └────────────────┼────────────────┴────────────────┘
                   │  (Emits agent_update SSE events)
                   ▼
          Assemble EvidenceBundle
                   │
                   ▼
          [Synthesis Agent]
          Generates draft findings referencing evidence items
                   │
                   ▼
          [Verification Agent]
          Cross-checks each draft finding against cited proof:
          - Supported
          - Partially Supported
          - Unsupported (flagged or dropped)
                   │
       ┌───────────┴───────────┐
       │                       │
At least 1 Supported      0 Supported
       │                       │
       ▼                       ▼
 Build Report             Workflow E triggered
 Overall Confidence %     "insufficient_evidence"
 P&ID Chain Included           │
       │                       │
       └───────────┬───────────┘
                   ▼
   Emit "investigation_complete" event
                   │
                   ▼
   Client fetches GET /investigations/{id}/report
   Renders Report Screen with Clickable Citations
```

#### Step-by-Step Breakdown:
1. **Query Submission & Background Dispatch:** The user enters a question. The backend creates an investigation record, writes the initial audit record, and initiates the orchestrator asynchronously in the background.
2. **Planner Agent:** 
   - Compares the query to the available corpus summary.
   - If unrelated to the refinery or plant operations (e.g. general trivia, financial markets), it immediately triggers **Workflow E**.
   - If relevant, decomposes the query into targeted sub-tasks for specialist agents.
3. **Parallel Specialist Agents Execution:**
   - **Document Agent:** Searches ChromaDB for relevant maintenance logs, inspection reports, and SOPs.
   - **Data Agent:** Queries time-series tables and computes deterministic trends, min/max values, and percentage changes (e.g., *vibration increased +76.2% over 6 months*). **No LLM arithmetic is used.**
   - **Vision Agent:** Traces the equipment in the P&ID graph and returns connectivity (e.g., Tank `T-101` $\rightarrow$ Pump `P-102` $\rightarrow$ Valve `V-204`).
   - **RAG/Spec Agent:** Retrieves official operating limits from manufacturer manuals (e.g., *ISO 10816 limit is 3.0 mm/s*).
   - **Real-Time Streaming:** As each agent finishes, an SSE `agent_update` event streams to the browser, updating the agent progress bar in real time.
4. **Evidence Bundle Assembly:** Results from all specialist agents are compiled into a unified, structured `EvidenceBundle`.
5. **Synthesis Agent:** Receives **only** the `EvidenceBundle`. Produces draft findings where every single claim explicitly lists the `evidence_refs` supporting it.
6. **Verification Agent:** Evaluates each draft finding strictly against the cited facts:
   - Categorizes each finding as `supported`, `partially_supported`, or `unsupported`.
   - Flags or suppresses unverified claims.
   - Computes an overall confidence score ($0\text{–}100\%$).
7. **Report Generation & Presentation:** Emits the `investigation_complete` SSE event. The UI loads the final report complete with findings, telemetry graphs, and interactive citation badges.

---

### Workflow C: Report Export Flow
* **Purpose:** Produce a tamper-evident, publication-ready PDF version of the investigation report for refinery leadership, HSE officers, and compliance records.
* **Code Reference:** [`export.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/routers/export.py)

```
 User clicks "Export Report" button in Report View
                        │
                        ▼
 POST /api/v1/investigations/{id}/export { format: "pdf" }
                        │
                        ▼
 Backend checks report status & loads findings
                        │
                        ▼
 ReportLab engine generates PDF using custom industrial styling
 (Dark Slate / Gold / Teal palette — no blue links)
                        │
                        ▼
 PDF saved to ./data/exports/{export_id}.pdf
                        │
                        ▼
 UI receives download_url ──► Browser triggers file download
```

---

### Workflow D: Immutable Audit Logging (Compliance & Safety)
* **Purpose:** Maintain an unalterable record of all investigations, who initiated them, what data was queried, which agents ran, and what conclusions were reached.
* **Code Reference:** [`audit.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/routers/audit.py), [`audit_service.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/services/audit_service.py)

```
 Investigation Created
           │
           ▼
 [First Write — Phase: CREATION]
 Records: User ID, Department, Query text, Created Timestamp
           │
           ▼
 Investigation Executes (Workflow B)
           │
           ▼
 Investigation Resolves (Completed / Insufficient Evidence / Failed)
           │
           ▼
 [Second Write — Phase: RESOLUTION]
 Appends: Agents invoked, Verification status, Final confidence score, Resolved timestamp
           │
           ▼
 Immutable Log Entry Persisted
 (API enforces GET only: NO delete, patch, or put routes exist)
```

* **Two-Step Guarantee:** Logging occurs at creation **and** resolution. Even if a server crashes, a network cable drops, or a query fails, an indelible audit footprint remains.
* **API Shielding:** The audit API provides **only** a `GET /api/v1/audit-log` endpoint. There are no modifying endpoints, ensuring records cannot be altered or removed.

---

### Workflow E: Out-of-Scope & Insufficient Evidence Handling
* **Purpose:** The core anti-hallucination circuit breaker. When the system lacks verifiable facts, it explicitly refuses to answer rather than fabricating details.
* **Code Reference:** [`planner.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/agents/planner.py), [`verification.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/agents/verification.py), [`investigation.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/orchestrator/investigation.py#L366-L376)

#### Trigger Points:
1. **Trigger 1 (Early Refusal via Planner):**
   - The user query is completely outside the domain of the ingested plant corpus (e.g., *"What is the market price of gold today?"*).
   - `planner.is_in_scope` is marked `false`.
   - The entire specialist agent pipeline is skipped, conserving GPU/CPU cycles.
2. **Trigger 2 (Late Refusal via Verification Agent):**
   - The query sounds plausible, but upon searching, the specialist agents find no relevant documents, sensor values, or drawings.
   - The Verification Agent finds **0 supported findings**.
   - The system refuses to output an unverified report.

#### Result in UI:
The system emits an `insufficient_evidence` SSE event. The frontend displays a dedicated **amber advisory card** indicating what information was missing, rather than rendering an error or false information.

---

### Interactive Source Viewer Flow
* **Purpose:** Complete transparency. Allows engineers to click any citation in a finding to immediately inspect the source file side-by-side.
* **Code Reference:** [`evidence.py`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/backend/app/routers/evidence.py), [`page.tsx`](file:///c:/Users/harsh/OneDrive/Desktop/kavachai/frontend/app/page.tsx)

```
 Final Report displays verified claim:
 "Vibration increased +76% exceeding ISO 10816 limits [Doc: Inspection_Jul, p. 3]"
                                │
               Engineer clicks citation pill
                                │
                                ▼
             GET /api/v1/evidence/{source_id}?page=3
                                │
                                ▼
     Backend fetches raw file from Object Store & extracts page
                                │
                                ▼
         UI opens split-screen Source Viewer drawer
   (Displays exact PDF excerpt, spreadsheet rows, or P&ID chain)
```

---

### Failure & Graceful Degradation Handling

| Potential Failure Point | System Degradation & Fallback Behavior |
|---|---|
| **Vision Agent timeout or missing P&ID** | The pipeline continues uninterrupted. The P&ID diagram section is omitted from the final report rather than displaying inaccurate relationships. |
| **Data Agent finds no telemetry rows** | Data trend section is gracefully omitted. The report relies on textual inspection logs, and the confidence score reflects the absence of quantitative telemetry. |
| **Browser tab closes / SSE disconnects** | The investigation runs as an independent server-side task. When the user reconnects, calling `GET /api/v1/investigations/{id}/report` retrieves the finished report. |

---

## 4. End-to-End Summary Matrix

| Workflow | Primary Trigger | Key Technologies & Agents | Primary Output / Result |
|---|---|---|---|
| **Workflow A** (Ingestion) | Admin uploads files | `PyMuPDF`, `pandas`, `NetworkX`, `ChromaDB` | Vectorized chunks, SQL telemetry, Graph nodes, Raw files |
| **Workflow B** (Investigation) | Engineer submits query | `Planner`, `Doc`, `Data`, `Vision`, `RAG`, `Synthesis`, `Verifier` | Live SSE timeline, Verified final report with citations |
| **Workflow C** (Export) | User clicks "Export" | `ReportLab`, FastAPI streaming | Formal PDF report |
| **Workflow D** (Audit Log) | System-wide events | SQLAlchemy, SQLite/PostgreSQL (Append-Only) | Regulatory immutable log trail |
| **Workflow E** (Refusal) | Out-of-scope / 0 proof | `Planner`, `Verification Agent` | Amber "Insufficient Evidence" safety card |
| **Source Viewer** | User clicks citation | Local Object Store, Next.js Drawer | Raw document page excerpt or telemetry rows |
