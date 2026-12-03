from uuid import uuid4

from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

def main() -> None:
    chat_url        = "http://localhost:8000/v1"
    embedding_url  = "http://localhost:8081/v1"
    litellm_url     = "http://localhost:4000/v1"
    api_key         = "sk-master-key"
    test_value      = "Hello, World!"
    chat_model      = "chat-default"
    embedding_model = "embedding-default"

    c = OpenAI(
        base_url=chat_url,
        api_key=api_key,
    )

    print("Testing chat model...")
    test_chat_model(c, chat_url, api_key, test_value, chat_model)

    c.base_url = embedding_url

    print("Testing embedding model...")
    embedding = test_embed_model(c, embedding_url, api_key, test_value, embedding_model)

    c.base_url = litellm_url
    print("Testing litellm chat response...")
    test_chat_model(c, litellm_url, api_key, test_value, chat_model)

    print("Testing litellm embeddings...")
    test_embed_model(c, litellm_url, api_key, test_value, embedding_model)

    test_qdrant_client(embedding)


def test_chat_model(client, url, api_key, test_value, chat_model):
    resp = client.chat.completions.create(
        model=chat_model,
        messages=[
            {
                "role": "user",
                "content": "Say " + test_value
            }
        ]
    )

    if test_value.lower() in resp.choices[0].message.content.lower():
        print(f"Successfully received response from {chat_model}!")
    else:
        print("Chat model response failed:\nresponse output:\n", resp.choices[0].message.content)

def test_embed_model(client, url, api_key, test_value, embedding_model) -> list[float]:
    resp = client.embeddings.create(
        model=embedding_model,
        input=test_value,
        encoding_format="float"
    )

    embedding = resp.data[0].embedding
    if len(embedding) == 1024:
        print(f"Successfully got response from {embedding_model}!")
    else:
        print("Embedding model response failed:\nresponse output:\n", embedding)

    return embedding


def test_qdrant_client(embedding: list[float]) -> None:
    collection_name = f"stack_smoke_test_{uuid4().hex}"
    point_id = str(uuid4())
    payload = {"text": "Qdrant smoke test"}
    qdrant = QdrantClient(url="http://localhost:6333")
    collection_created = False

    try:
        collection_created = qdrant.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=len(embedding), distance=Distance.COSINE),
        )
        if not collection_created:
            raise RuntimeError(f"Could not create Qdrant collection {collection_name!r}")

        qdrant.upsert(
            collection_name=collection_name,
            points=[PointStruct(id=point_id, vector=embedding, payload=payload)],
            wait=True,
        )

        result = qdrant.query_points(
            collection_name=collection_name,
            query=embedding,
            limit=1,
            with_payload=True,
        )
        if not result.points or result.points[0].id != point_id:
            raise RuntimeError("Qdrant did not return the inserted point")
        if result.points[0].payload != payload:
            raise RuntimeError("Qdrant returned an unexpected point payload")

        print("Successfully created, stored, and queried a Qdrant point!")
    finally:
        try:
            if collection_created:
                qdrant.delete_collection(collection_name)
        finally:
            qdrant.close()


if __name__ == "__main__":
    main()  

