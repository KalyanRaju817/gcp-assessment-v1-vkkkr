from pathlib import Path
from pypdf import PdfReader


def extract_text(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)

    pages = []

    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)

    return "\n".join(pages).strip()


def chunk_text(
    text: str,
    chunk_size: int = 800,
    overlap: int = 100,
) -> list[str]:

    if not text.strip():
        return []

    text = " ".join(text.split())

    chunks = []
    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


def load_documents(
    directory: str | None = None,
) -> list[dict]:

    if directory is None:

        gcs_directory = Path(
            "data/gcs_policies"
        )

        sample_directory = Path(
            "data/sample_documents"
        )

        if gcs_directory.exists() and any(
            gcs_directory.glob("*.pdf")
        ):
            directory = str(gcs_directory)

        else:
            directory = str(sample_directory)

    documents = []

    for pdf_path in sorted(
        Path(directory).glob("*.pdf")
    ):

        text = extract_text(str(pdf_path))

        chunks = chunk_text(text)

        for index, chunk in enumerate(chunks):

            documents.append(
                {
                    "id": f"{pdf_path.stem}-{index}",
                    "text": chunk,
                    "metadata": {
                        "source": pdf_path.name,
                        "chunk_index": index,
                    },
                }
            )

    return documents