import pandas as pd

from sentence_transformers import SentenceTransformer
from qdrant_client.local.qdrant_local import QdrantLocal
from qdrant_client.http.models import VectorParams, Distance, PointStruct


class QdrantIndexer:
    def __init__(
        self,
        qdrant_path: str,
        collection_name: str,
        embedding_size: int,
        model_name: str,
    ):
        print("Инициализация QdrantIndexer...")
        self.collection_name = collection_name
        self.embedding_size = embedding_size
        self.qdrant = QdrantLocal(location=qdrant_path)

        print("Загрузка модели SentenceTransformer...")
        self.model = SentenceTransformer(model_name)
        print("Модель загружена.")

    def collection_exists(self) -> bool:
        return self.qdrant.collection_exists(self.collection_name)

    def recreate_collection(self) -> None:
        print("Создание коллекции в Qdrant...")
        self.qdrant.recreate_collection(
            collection_name=self.collection_name,
            vectors_config={
                "text": VectorParams(size=self.embedding_size, distance=Distance.COSINE),
                "category": VectorParams(size=self.embedding_size, distance=Distance.COSINE),
            },
        )
        print("Коллекция создана.")

    def generate_vectors(self, df: pd.DataFrame) -> pd.DataFrame:
        vectorized_df = df.copy()

        print("Генерация text_vector...")
        vectorized_df["text_vector"] = self.model.encode(
            vectorized_df["text"].tolist(),
            show_progress_bar=True,
        ).tolist()

        print("Генерация category_vector...")
        vectorized_df["category_vector"] = self.model.encode(
            vectorized_df["category"].tolist(),
            show_progress_bar=True,
        ).tolist()

        print("Векторы сгенерированы.")
        return vectorized_df

    def upsert_data(self, df: pd.DataFrame) -> None:
        vectorized_df = self.generate_vectors(df)

        points = [
            PointStruct(
                id=int(row["id"]),
                vector={
                    "text": row["text_vector"],
                    "category": row["category_vector"],
                },
                payload={
                    "category": row["category"],
                    "text": row["text"],
                    "url": row["url"],
                },
            )
            for _, row in vectorized_df.iterrows()
        ]
        print(f"Подготовлено points: {len(points)}")
        print("Upsert в Qdrant...")
        self.qdrant.upsert(
            collection_name=self.collection_name,
            wait=True,
            points=points,
        )
        print("Upsert завершён.")

    def setup_and_index(self, df: pd.DataFrame, force_recreate: bool = False) -> None:
        if force_recreate:
            print("Принудительное пересоздание коллекции...")
            self.recreate_collection()
            self.upsert_data(df)
            return

        if not self.collection_exists():
            print("Коллекция не найдена. Создаём и индексируем...")
            self.recreate_collection()
            self.upsert_data(df)
        else:
            print("Коллекция уже существует. Индексация пропущена.")