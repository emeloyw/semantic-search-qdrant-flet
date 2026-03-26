import pandas as pd
import flet as ft

from app.config import (
    DATA_FILE_PATH,
    QDRANT_PATH,
    COLLECTION_NAME,
    EMBEDDING_SIZE,
    TOP_K,
    MODEL_NAME,
    SAMPLE_SIZE,
)
from app.data_loader import DataLoader, DataLoaderError
from app.indexer import QdrantIndexer
from app.search_service import SearchService
from app.ui import SearchUI


def bootstrap():
    try:
        loader = DataLoader(DATA_FILE_PATH, sample_size=SAMPLE_SIZE)
        dataset_df = loader.load_and_clean()
        print(f"Данные загружены: {len(dataset_df)} строк")
    except DataLoaderError as e:
        print(f"Ошибка загрузки данных: {e}")
        dataset_df = pd.DataFrame(
            {
                "category": ["Test"],
                "text": ["Test document"],
                "id": [0],
                "url": ["#"],
            }
        )

    indexer = QdrantIndexer(
        qdrant_path=str(QDRANT_PATH),
        collection_name=COLLECTION_NAME,
        embedding_size=EMBEDDING_SIZE,
        model_name=MODEL_NAME,
    )

    indexer.setup_and_index(dataset_df, force_recreate=False)

    search_service = SearchService(
        indexer=indexer,
        top_k=TOP_K,
    )

    return search_service


search_service = bootstrap()


def main(page: ft.Page):
    ui = SearchUI(
        page=page,
        search_service=search_service,
        collection_name=COLLECTION_NAME,
        embedding_size=EMBEDDING_SIZE,
        top_k=TOP_K,
    )
    ui.build()


if __name__ == "__main__":
    ft.run(main)