import os
from pathlib import Path

from google.cloud import storage


BUCKET_NAME = os.getenv("GCS_BUCKET")
GCS_PREFIX = "policies/"
LOCAL_DIR = Path("data/gcs_policies")


def download_documents():

    if not BUCKET_NAME:
        raise ValueError(
            "GCS_BUCKET environment variable is not set"
        )

    LOCAL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    client = storage.Client()

    bucket = client.bucket(BUCKET_NAME)

    blobs = bucket.list_blobs(
        prefix=GCS_PREFIX
    )

    downloaded = 0

    for blob in blobs:

        if blob.name.endswith("/"):
            continue

        if not blob.name.lower().endswith(".pdf"):
            continue

        filename = Path(blob.name).name

        destination = LOCAL_DIR / filename

        blob.download_to_filename(
            str(destination)
        )

        print(
            f"Downloaded: {blob.name} -> {destination}"
        )

        downloaded += 1

    print(
        f"Total PDF documents downloaded: {downloaded}"
    )
if __name__ == "__main__":
    download_documents()