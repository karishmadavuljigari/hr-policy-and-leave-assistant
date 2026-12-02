
import math
import os
from functools import lru_cache
from typing import Literal

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load configuration from the project's .env file.
load_dotenv()

EmbeddingTask = Literal["RETRIEVAL_DOCUMENT", "RETRIEVAL_QUERY"]


@lru_cache(maxsize=1)
def get_gemini_client() -> genai.Client:
    """Create and reuse one Gemini API client."""

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key or api_key == "your_gemini_api_key_here":
        raise RuntimeError("GOOGLE_API_KEY is missing from the environment.")

    return genai.Client(api_key=api_key)


def normalize_embedding(
    values: list[float],
    dimensions: int,
) -> list[float]:
    """Validate and normalize one embedding vector."""

    vector = [float(value) for value in values]

    if len(vector) != dimensions:
        raise RuntimeError(
            f"Expected {dimensions} dimensions, received {len(vector)}."
        )

    if not all(math.isfinite(value) for value in vector):
        raise RuntimeError("Embedding contains invalid numeric values.")

    magnitude = math.sqrt(sum(value * value for value in vector))

    if magnitude == 0:
        raise RuntimeError("Embedding has zero magnitude.")

    return [value / magnitude for value in vector]


def generate_embeddings(
    texts: list[str],
    task_type: EmbeddingTask,
) -> list[list[float]]:
    """Generate normalized embeddings for multiple text inputs."""

    if not texts:
        raise ValueError("At least one text is required.")

    if any(not text or not text.strip() for text in texts):
        raise ValueError("All input texts must be non-empty.")

    dimensions = int(os.getenv("GEMINI_EMBEDDING_DIMENSIONS", "1536"))

    model = os.getenv(
        "GEMINI_EMBEDDING_MODEL",
        "gemini-embedding-001",
    )

    if dimensions != 1536:
        raise ValueError("This project currently expects 1536 dimensions.")

    client = get_gemini_client()

    response = client.models.embed_content(
        model=model,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=dimensions,
        ),
    )

    if not response.embeddings:
        raise RuntimeError("Gemini returned no embeddings.")

    if len(response.embeddings) != len(texts):
        raise RuntimeError(
            f"Expected {len(texts)} embeddings, "
            f"received {len(response.embeddings)}."
        )

    normalized_vectors = []

    for embedding in response.embeddings:
        if not embedding.values:
            raise RuntimeError("Gemini returned an empty embedding.")

        normalized_vectors.append(
            normalize_embedding(embedding.values, dimensions)
        )

    return normalized_vectors


def generate_embedding(
    text: str,
    task_type: EmbeddingTask,
) -> list[float]:
    """Generate one normalized embedding."""

    return generate_embeddings([text], task_type)[0]


def embed_document(text: str) -> list[float]:
    """Generate an embedding for one policy document chunk."""

    return generate_embedding(text, "RETRIEVAL_DOCUMENT")


def embed_query(text: str) -> list[float]:
    """Generate an embedding for an employee question."""

    return generate_embedding(text, "RETRIEVAL_QUERY")


def embed_documents(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for multiple policy document chunks."""

    return generate_embeddings(texts, "RETRIEVAL_DOCUMENT")
