from fastapi import FastAPI
from pydantic import BaseModel
from google.cloud import bigquery

from src.rag.retriever import search
from src.rag.generator import generate_answer


app = FastAPI(
    title="Aurora Policy & Analytics Assistant",
    version="1.0.0"
)


class QuestionRequest(BaseModel):
    question: str


# --------------------------------------------------
# Health Check
# --------------------------------------------------

@app.get("/health")
def health():

    return {
        "status": "ok",
        "service": "Aurora Policy & Analytics Assistant"
    }


# --------------------------------------------------
# RAG Policy Assistant
# --------------------------------------------------

@app.post("/ask")
def ask(request: QuestionRequest):

    question = request.question.strip()

    # Simple greeting handling
    greetings = {
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening"
    }

    if question.lower() in greetings:

        return {
            "question": question,
            "answer": (
                "Hi! I can help with Aurora refund "
                "and warranty policies. What would "
                "you like to know?"
            ),
            "sources": []
        }

    # Retrieve relevant policy chunks
    results = search(
        question,
        top_k=3
    )

    # Generate grounded answer
    answer = generate_answer(
        question,
        results
    )

    # Extract unique sources
    sources = []

    for metadata in results["metadatas"][0]:

        source = metadata.get(
            "source",
            "unknown"
        )

        if source not in sources:
            sources.append(source)

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }


# --------------------------------------------------
# BigQuery + Dataform Refund Analytics
# --------------------------------------------------

@app.get("/analytics/refunds")
def refund_analytics():

    client = bigquery.Client()

    project_id = client.project

    # Dataform transforms the raw transactions table
    # into the analytics-ready refund_summary table.
    #
    # FastAPI only reads the Dataform output here.
    query = f"""
        SELECT
            status,
            transaction_count,
            total_amount,
            average_amount
        FROM `{project_id}.aura.refund_summary`
        ORDER BY total_amount DESC
    """

    rows = client.query(query).result()

    data = []

    for row in rows:

        data.append({
            "status": row.status,
            "transaction_count": row.transaction_count,
            "total_amount": float(row.total_amount),
            "average_amount": float(row.average_amount)
        })

    return {
        "source": "BigQuery",
        "table": "aura.refund_summary",
        "data": data
    }