"""Sentence Transformer helpers used to create document and query vectors."""

from functools import lru_cache

from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _load_model() -> SentenceTransformer:
    """Load the small local embedding model once per application process."""
    return SentenceTransformer(MODEL_NAME, device="cpu")


def embed_text(text: str) -> list[float]:
    """Convert one piece of text into a normalized embedding vector."""
    if not text.strip():
        raise ValueError("Text must not be empty.")

    vector = _load_model().encode(
        text,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return vector.tolist()
