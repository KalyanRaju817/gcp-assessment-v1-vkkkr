import os
import hashlib
import math

from google import genai
from google.genai import types


EMBEDDING_DIMENSIONS = 128


def local_embedding(text: str) -> list[float]:
    """
    Deterministic local embedding used in MOCK mode.
    """

    vector = [0.0] * EMBEDDING_DIMENSIONS

    for word in text.lower().split():

        digest = hashlib.sha256(
            word.encode("utf-8")
        ).digest()

        index = int.from_bytes(
            digest[:4],
            "big"
        ) % EMBEDDING_DIMENSIONS

        vector[index] += 1.0

    magnitude = math.sqrt(
        sum(value * value for value in vector)
    )

    if magnitude:

        vector = [
            value / magnitude
            for value in vector
        ]

    return vector


def get_client():

    return genai.Client(
        vertexai=True,
        project=os.environ["GOOGLE_CLOUD_PROJECT"],
        location=os.getenv(
            "GOOGLE_CLOUD_LOCATION",
            "us-central1"
        )
    )


def embed_documents(
    texts: list[str],
) -> list[list[float]]:

    mode = os.getenv(
        "GCP_MODE",
        "mock"
    ).lower()

    if mode != "live":

        return [
            local_embedding(text)
            for text in texts
        ]

    client = get_client()

    response = client.models.embed_content(
        model="text-embedding-005",
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT"
        )
    )

    return [
        embedding.values
        for embedding in response.embeddings
    ]


def embed_query(
    text: str,
) -> list[float]:

    mode = os.getenv(
        "GCP_MODE",
        "mock"
    ).lower()

    if mode != "live":

        return local_embedding(text)

    client = get_client()

    response = client.models.embed_content(
        model="text-embedding-005",
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )

    return response.embeddings[0].values