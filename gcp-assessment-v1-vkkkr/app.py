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


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "Aurora Policy & Analytics Assistant"
    }


@app.post("/ask")
def ask(request: QuestionRequest):

    question = request.question.strip()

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

    results = search(
        question,
        top_k=3
    )

    answer = generate_answer(
        question,
        results
    )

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


@app.get("/analytics/refunds")
def refund_analytics():

    client = bigquery.Client()

    project_id = client.project

    query = f"""
        SELECT
            status,
            COUNT(*) AS transaction_count,
            ROUND(SUM(amount), 2) AS total_amount,
            ROUND(AVG(amount), 2) AS average_amount
        FROM `{project_id}.aura.transactions`
        WHERE issue_type = 'REFUND'
        GROUP BY status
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
        "table": "aura.transactions",
        "data": data
    }
