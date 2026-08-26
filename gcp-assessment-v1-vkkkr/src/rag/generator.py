import os

from google import genai


def get_client():

    return genai.Client(
        vertexai=True,
        project=os.environ["GOOGLE_CLOUD_PROJECT"],
        location=os.getenv(
            "GOOGLE_CLOUD_LOCATION",
            "us-central1"
        )
    )


def generate_answer(
    question: str,
    results: dict,
) -> str:

    context = "\n\n".join(
        results["documents"][0]
    )

    prompt = f"""
You are a policy assistant.

Answer the user's question using ONLYY
the provided policy context.

If the answer is not present in the
context, say that the information is
not available.

Policy context:
{context}

Question:
{question}
"""

    client = get_client()

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text