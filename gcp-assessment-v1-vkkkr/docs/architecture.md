# Aurora Policy & Analytics Assistant — Architecture

```text
                    ┌──────────────────────┐
                    │   Google Cloud       │
                    │   Storage (GCS)      │
                    │                      │
                    │ refund_policy.pdf    │
                    │ warranty_policy.pdf  │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │   GCS Ingestion      │
                    │  src/ingestion/      │
                    │    gcs_ingest.py     │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ PDF Extraction       │
                    │ + Chunking           │
                    │ src/rag/chunker.py   │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Gemini Embeddings    │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │     ChromaDB         │
                    │   Vector Store       │
                    └──────────┬───────────┘
                               │
                               ▼
                         ┌───────────┐
                         │ Retriever │
                         └─────┬─────┘
                               │
                               ▼
                         ┌───────────┐
                         │  Gemini   │
                         │ Generator │
                         └─────┬─────┘
                               │
                               ▼
                         ┌───────────┐
                         │ FastAPI   │
                         │   /ask    │
                         └─────┬─────┘
                               │
                               ▼
                         ┌───────────┐
                         │Streamlit  │
                         │    UI     │
                         └───────────┘


       ANALYTICS / ELT PATH
       
┌──────────────────────┐
│ BigQuery             │
│ aura.transactions    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│      Dataform        │
│ refund_summary.sqlx  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ BigQuery             │
│ aura.refund_summary  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ FastAPI              │
│ /analytics/refunds   │
└──────────┬───────────┘
           │
           ▼
      Streamlit UI
```

## Components

| Component             | Responsibility                                    |
| --------------------- | ------------------------------------------------- |
| **GCS**               | Stores policy PDF documents                       |
| **GCS Ingestion**     | Downloads policy documents from GCS               |
| **Chunker**           | Extracts PDF text and creates overlapping chunks  |
| **Gemini Embeddings** | Converts chunks/questions into vectors            |
| **ChromaDB**          | Stores and searches document vectors              |
| **Retriever**         | Retrieves relevant policy chunks                  |
| **Gemini**            | Generates grounded answers from retrieved context |
| **BigQuery**          | Stores transaction data                           |
| **Dataform**          | Transforms `transactions` into `refund_summary`   |
| **FastAPI**           | Exposes RAG and analytics APIs                    |
| **Streamlit**         | Provides the user interface                       |

## Data Flow

**Policy RAG:**

`GCS → Ingestion → PDF Extraction → Chunking → Embeddings → ChromaDB → Retrieval → Gemini → FastAPI → UI`

**Analytics:**

`BigQuery transactions → Dataform → BigQuery refund_summary → FastAPI → UI`

**Design separation:** Dataform owns the analytics transformation, while FastAPI consumes the resulting `aura.refund_summary` table rather than duplicating the aggregation logic.
