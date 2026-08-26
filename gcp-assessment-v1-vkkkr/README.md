# Aurora Policy & Analytics Assistant

A lightweight **GCP-based RAG + transaction analytics MVP** built for a 3-hour cloud/GenAI hackathon assessment.

The application combines unstructured policy documents with structured transaction data and provides a simple API and Streamlit UI for answering policy questions and viewing refund analytics.

## 1. Problem

Customer-support teams need to answer questions such as:

* How long does a customer have to request a refund?
* When is a replacement available?
* What does the warranty cover?
* How many refund transactions failed?
* What is the total value of failed refund transactions?

The solution combines **RAG for policy knowledge** and **BigQuery/Dataform for transaction analytics**.

---

## 2. Architecture

```text
                         ┌──────────────────────┐
                         │       GCS Bucket      │
                         │   Policy PDF files    │
                         └──────────┬───────────┘
                                    │
                                    │ OBJECT_FINALIZE
                                    ▼
                         ┌──────────────────────┐
                         │       Pub/Sub        │
                         │  rag-document-events │
                         └──────────────────────┘
                                    │
                         Event notification path
                         (subscriber not deployed
                              in this MVP)


 Local RAG Development
 ┌───────────────────────────┐
 │ data/sample_documents/    │
 │ refund_policy.pdf         │
 │ warranty_policy.pdf       │
 └─────────────┬─────────────┘
               │
               ▼
        Text Extraction
               │
               ▼
           Chunking
               │
               ▼
      Gemini Embeddings
      text-embedding-005
               │
               ▼
           ChromaDB
               │
               ▼
          Semantic Search
               │
               ▼
             Gemini
               │
               ▼
           FastAPI API
               │
               ▼
          Streamlit UI


 Structured Analytics

 transactions.csv
        │
        ▼
       GCS
        │
        ▼
    BigQuery
        │
        ▼
     Dataform
        │
        ▼
 aura.refund_summary
        │
        ▼
     FastAPI API
        │
        ▼
    Streamlit UI
```

---

## 3. GCP Services Used

| Service                 | Purpose                                                         |
| ----------------------- | --------------------------------------------------------------- |
| **Cloud Storage (GCS)** | Cloud landing zone for policy documents and input data          |
| **Pub/Sub**             | Event notification layer for newly finalized GCS policy objects |
| **BigQuery**            | Structured transaction storage and analytics                    |
| **Dataform**            | SQL-based transformation/ELT for refund analytics               |
| **Vertex AI / Gemini**  | Embeddings and grounded answer generation                       |
| **ChromaDB**            | Vector storage and semantic retrieval                           |
| **FastAPI**             | Backend API                                                     |
| **Streamlit**           | Simple user interface                                           |
| **Git/GitHub**          | Source control and incremental commits                          |

---

## 4. Important MVP Design Decision

The MVP intentionally avoids unnecessary production complexity.

GCS and Pub/Sub are configured so that a policy upload generates an `OBJECT_FINALIZE` event.

The Pub/Sub publishing path has been validated, but a deployed subscriber/consumer is **out of scope for the 3-hour MVP**.

The current RAG indexing flow is:

```text
Local policy PDF
      ↓
Text extraction
      ↓
Chunking
      ↓
Gemini embedding
      ↓
ChromaDB
```

In a production extension, the same ingestion logic can be triggered by:

```text
GCS
 ↓
Pub/Sub
 ↓
Cloud Run / Cloud Function
 ↓
RAG ingestion
```

This keeps the MVP small while demonstrating the intended event-driven architecture.

---

## 5. RAG Pipeline

### Document ingestion

Policy PDFs are stored during development under:

```text
data/sample_documents/
```

The documents are processed using:

```text
src/rag/chunker.py
```

The pipeline:

1. Extract text from PDF.
2. Split text into chunks.
3. Generate embeddings.
4. Store chunks and embeddings in ChromaDB.

### Embeddings

Embedding implementation:

```text
src/rag/embeddings.py
```

The live GCP mode uses:

```text
text-embedding-005
```

with:

```text
RETRIEVAL_DOCUMENT
```

for documents and:

```text
RETRIEVAL_QUERY
```

for user questions.

Set:

```bash
export GCP_MODE=live
```

### Retrieval

The retriever:

```text
src/rag/retriever.py
```

performs semantic similarity search against:

```text
data/chroma
```

The top relevant chunks are passed to Gemini for grounded answer generation.

---

## 6. BigQuery Analytics

Transaction data is stored in:

```text
Project:  gcp-assessment-v1-vkkkr
Dataset:  aura
Table:    transactions
```

Schema:

```text
transaction_id
customer_id
amount
status
transaction_date
issue_type
product_id
order_id
```

Example analytics:

```text
Total transactions:       8
Successful transactions:  5
Failed transactions:      2
Fraud review:             1
Total amount:       109696.00
```

---

## 7. Dataform

Dataform transforms the source transaction table into:

```text
aura.refund_summary
```

The transformation is defined in:

```text
dataform/definitions/refund_summary.sqlx
```

The transformation calculates:

```text
status
transaction_count
total_amount
average_amount
```

For example:

```text
FAILED
2 transactions
76250 total amount
38125 average amount
```

The flow is:

```text
aura.transactions
       ↓
     Dataform
       ↓
aura.refund_summary
```

This demonstrates a simple **ELT workflow using BigQuery + Dataform**.

---

## 8. FastAPI

The backend exposes the main application functionality.

### Health check

```http
GET /health
```

### Ask policy question

```http
POST /ask
```

Example:

```json
{
  "question": "How long do customers have to request a refund?"
}
```

The response contains:

```json
{
  "question": "...",
  "answer": "...",
  "sources": [
    "refund_policy.pdf"
  ]
}
```

### Refund analytics

```http
GET /analytics/refunds
```

This retrieves the Dataform-generated BigQuery table.

---

## 9. Streamlit UI

The application provides a simple UI for:

### Policy Assistant

Users can ask questions about:

* Refund policies
* Warranty policies
* Replacement rules

The answer is generated using retrieved policy context.

### Refund Analytics

The UI displays the BigQuery/Dataform refund summary.

The goal is not to build a complex frontend, but to demonstrate an end-to-end working application.

---

## 10. Project Structure

```text
gcp-assessment-v1-vkkkr/
│
├── data/
│   ├── sample_documents/
│   │   ├── refund_policy.pdf
│   │   └── warranty_policy.pdf
│   │
│   └── chroma/
│
├── dataform/
│   └── definitions/
│       └── refund_summary.sqlx
│
├── src/
│   ├── api/
│   │   └── app.py
│   │
│   └── rag/
│       ├── chunker.py
│       ├── embeddings.py
│       ├── generator.py
│       └── retriever.py
│
├── ui/
│   └── app.py
│
├── requirements.txt
├── README.md
└── ...
```

---

## 11. Environment Setup

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Set the project:

```bash
export PROJECT_ID="gcp-assessment-v1-vkkkr"
export GOOGLE_CLOUD_PROJECT="$PROJECT_ID"
export GOOGLE_CLOUD_LOCATION="us-central1"
export GCP_MODE="live"
```

Authenticate with Google Cloud if required:

```bash
gcloud auth application-default login
```

---

## 12. Build the RAG Index

Run:

```bash
python - <<'PY'
from src.rag.retriever import build_index
build_index()
PY
```

Verify ChromaDB:

```bash
python - <<'PY'
import chromadb

client = chromadb.PersistentClient(path="data/chroma")
collection = client.get_collection("aurora_policies")

print("Collection:", collection.name)
print("Documents:", collection.count())
PY
```

---

## 13. Run FastAPI

```bash
uvicorn src.api.app:app --host 0.0.0.0 --port 8080
```

Test:

```bash
curl http://localhost:8080/health
```

Test RAG:

```bash
curl -X POST http://localhost:8080/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"How long do customers have to request a refund?"}'
```

Test analytics:

```bash
curl http://localhost:8080/analytics/refunds
```

---

## 14. Run Streamlit

```bash
streamlit run ui/app.py \
  --server.port 8501 \
  --server.address 0.0.0.0
```

Open the Cloud Shell Web Preview on port `8501`.

---

## 15. GCS and Pub/Sub

Policy bucket:

```text
gs://gcp-assessment-v1-vkkkr-data-20260823
```

Policies are stored under:

```text
policies/
```

Pub/Sub topic:

```text
rag-document-events
```

Subscription:

```text
rag-document-events-sub
```

GCS is configured to publish:

```text
OBJECT_FINALIZE
```

events for:

```text
policies/
```

Example validation:

```bash
gcloud storage buckets notifications list \
  gs://gcp-assessment-v1-vkkkr-data-20260823
```

A policy upload can be tested with:

```bash
gcloud storage cp \
  data/sample_documents/refund_policy.pdf \
  gs://gcp-assessment-v1-vkkkr-data-20260823/policies/test_refund_policy.pdf
```

Then verify the event:

```bash
gcloud pubsub subscriptions pull rag-document-events-sub \
  --limit=1 \
  --auto-ack
```

---

## 16. Dataform Workflow

Dataform repository:

```text
aurora-dataform
```

Development workspace:

```text
dev
```

Transformation:

```text
dataform/definitions/refund_summary.sqlx
```

Workflow:

```text
Compile
   ↓
Execute
   ↓
BigQuery aura.refund_summary
```

Verify:

```bash
bq show "${PROJECT_ID}:aura.refund_summary"
```

Query:

```bash
bq query --use_legacy_sql=false \
'SELECT * FROM `gcp-assessment-v1-vkkkr.aura.refund_summary`'
```

---

## 17. Design Trade-offs

This project intentionally prioritizes a **working MVP over unnecessary infrastructure**.

### Included

* GCS
* Pub/Sub event publishing
* BigQuery
* Dataform
* SQL
* Python
* RAG
* Chunking
* Embeddings
* Vector search
* Gemini
* FastAPI
* Streamlit
* Git

### Deferred

* Deployed Pub/Sub subscriber
* Cloud Run ingestion worker
* Dataflow
* Composer/Airflow
* Dataplex
* Complex CI/CD
* Production-grade distributed vector database

These can be added later without changing the core architecture.

---

## 18. End-to-End Flow

### Policy question

```text
User
 ↓
Streamlit
 ↓
FastAPI /ask
 ↓
ChromaDB semantic retrieval
 ↓
Relevant policy chunks
 ↓
Gemini
 ↓
Grounded answer + sources
```

### Transaction analytics

```text
transactions.csv
 ↓
BigQuery aura.transactions
 ↓
Dataform
 ↓
aura.refund_summary
 ↓
FastAPI /analytics/refunds
 ↓
Streamlit
```

### Cloud document event path

```text
Policy PDF
 ↓
GCS
 ↓
OBJECT_FINALIZE
 ↓
Pub/Sub
 ↓
[subscriber can be added]
 ↓
RAG ingestion
```

---

## 19. Key Hackathon Talking Points

### Why GCS?

> GCS provides a durable cloud landing zone for unstructured policy documents instead of relying on application-local files.

### Why Pub/Sub?

> Pub/Sub decouples document-upload events from downstream processing. The MVP validates the event publishing path while keeping the subscriber out of scope for the 3-hour implementation.

### Why BigQuery?

> BigQuery provides scalable SQL analytics over structured transaction data.

### Why Dataform?

> Dataform provides version-controlled SQL transformations and demonstrates an ELT workflow from the raw transaction table to an analytics table.

### Why RAG?

> RAG allows the assistant to answer policy questions using retrieved enterprise documents rather than relying only on the model's pretrained knowledge.

### Why embeddings?

> Embeddings convert policy chunks and user questions into vectors so semantically relevant information can be retrieved.

### Why ChromaDB?

> ChromaDB provides a lightweight vector store suitable for the MVP and local development.

### Why FastAPI?

> FastAPI provides a simple Python backend that exposes both RAG and analytics functionality through REST endpoints.

---

## 20. Git Workflow

Changes are committed incrementally so the implementation history demonstrates the development process.

Example commits:

```text
feat: complete policy RAG API
feat: add explicit Chroma vector retrieval
feat: connect RAG ingestion to GCS policies
feat: add BigQuery transaction analytics
feat: add Dataform refund transformation
feat: add Streamlit MVP UI
refactor: retrieve policies from vector store
```

---

## 21. MVP Goal

The objective is a small but complete cloud/GenAI application:

```text
         Unstructured Data              Structured Data
               │                              │
              GCS                         BigQuery
               │                              │
          Policy PDFs                    Transactions
               │                              │
             RAG                          Dataform
               │                              │
           ChromaDB                   refund_summary
               │                              │
               └──────────┬───────────────────┘
                          │
                       FastAPI
                          │
                      Streamlit
                          │
                       User
```

The solution demonstrates practical understanding of **GCP services, data engineering, ETL/ELT, SQL, RAG, embeddings, GenAI, APIs, event-driven architecture, and Git** while remaining small enough to implement and explain within a 3-hour assessment.