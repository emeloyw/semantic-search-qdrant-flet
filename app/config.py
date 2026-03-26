from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE_PATH = BASE_DIR / "data" / "wikipedia_field_of_science.jsonl"
QDRANT_PATH = BASE_DIR / "qdrant_storage_flet"

COLLECTION_NAME = "wikipedia-multivector"
EMBEDDING_SIZE = 384
TOP_K = 5
MODEL_NAME = "all-MiniLM-L6-v2"
SAMPLE_SIZE = 100