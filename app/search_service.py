from qdrant_client.http.models import NamedVector


class SearchService:
    def __init__(self, indexer, top_k: int):
        self.indexer = indexer
        self.top_k = top_k

    def _encode_query(self, query: str):
        return self.indexer.model.encode([query])[0]

    def _format_results(self, qdrant_results: list) -> list[dict]:
        data = []

        for point in qdrant_results:
            text_snippet = point.payload["text"].replace("\n", " ").strip()

            data.append(
                {
                    "category": point.payload["category"],
                    "text": text_snippet[:100] + "..." if len(text_snippet) > 100 else text_snippet,
                    "url": point.payload["url"],
                    "score": f"{point.score:.4f}",
                }
            )

        return data

    def search(self, query: str, vector_name: str) -> list[dict]:
        query_vector = self._encode_query(query)

        results = self.indexer.qdrant.search(
            collection_name=self.indexer.collection_name,
            query_vector=NamedVector(name=vector_name, vector=query_vector),
            limit=self.top_k,
            with_vectors=False,
            with_payload=True,
        )

        return self._format_results(results)

    def search_text(self, query: str) -> list[dict]:
        return self.search(query, "text")

    def search_category(self, query: str) -> list[dict]:
        return self.search(query, "category")

    def search(self, query: str, vector_name: str) -> list[dict]:
        query_vector = self._encode_query(query)

        results = self.indexer.qdrant.search(
            collection_name=self.indexer.collection_name,
            query_vector=NamedVector(name=vector_name, vector=query_vector),
            limit=self.top_k,
            with_vectors=False,
            with_payload=True,
        )

        print(f"QUERY: {query}")
        print(f"VECTOR: {vector_name}")
        print(f"FOUND: {len(results)}")

        return self._format_results(results)