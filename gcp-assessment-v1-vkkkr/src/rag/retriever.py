import os
import chromadb

from src.rag.chunker import load_documents
from src.rag.embeddings import (
    embed_documents,
    embed_query,
)


client = chromadb.PersistentClient(
    path="data/chroma"
)


MODE = os.getenv(
    "GCP_MODE",
    "mock"
).lower()


COLLECTION_NAME = (
    "aurora_policies_live"
    if MODE == "live"
    else "aurora_policies_mock"
)


collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    configuration={
        "hnsw": {
            "space": "cosine"
        }
    }
)


def build_index():

    documents = load_documents()

    texts = [
        document["text"]
        for document in documents
    ]

    embeddings = embed_documents(
        texts
    )

    ids = [
        document["id"]
        for document in documents
    ]

    metadatas = [
        document["metadata"]
        for document in documents
    ]

    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(
        "Indexed:",
        len(documents)
    )

    print(
        "Mode:",
        MODE
    )

    print(
        "Collection:",
        COLLECTION_NAME
    )


def search(
    question: str,
    top_k: int = 3,
):

    query_embedding = embed_query(
        question
    )

    results = collection.query(
        query_embeddings=[
            query_embedding
        ],
        n_results=top_k
    )

    return results