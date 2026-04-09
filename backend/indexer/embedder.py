import os
import hashlib
from dotenv import load_dotenv
from openai import AzureOpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from indexer.chunker import Chunk
from typing import List

load_dotenv()

VECTOR_SIZE = 1536

azure_client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-02-01"
)

qdrant = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)


def get_collection_name(github_url: str) -> str:
    clean = github_url.replace("https://github.com/", "").replace("/", "_").replace("-", "_").replace(".", "_")
    return f"repo_{clean}".lower()


def create_collection(collection_name: str):
    existing = [c.name for c in qdrant.get_collections().collections]
    if collection_name not in existing:
        qdrant.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE)
        )
        qdrant.create_payload_index(
            collection_name=collection_name,
            field_name="file_path",
            field_schema="keyword"
        )
        print(f"Collection '{collection_name}' created with payload index.")
    else:
        print(f"Collection '{collection_name}' already exists.")


def embed_chunks(chunks: List[Chunk], collection_name: str, batch_size: int = 100):
    create_collection(collection_name)

    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        texts = [c.content for c in batch]

        response = azure_client.embeddings.create(
            input=texts,
            model=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")
        )

        points = []
        for j, chunk in enumerate(batch):
            vector = response.data[j].embedding
            points.append(PointStruct(
                id=hashlib.md5(f"{chunk.file_path}:{chunk.start_line}:{chunk.end_line}".encode()).hexdigest(),
                vector=vector,
                payload={
                    "content": chunk.content,
                    "file_path": chunk.file_path,
                    "chunk_type": chunk.chunk_type,
                    "name": chunk.name,
                    "start_line": chunk.start_line,
                    "end_line": chunk.end_line
                }
            ))

        qdrant.upsert(collection_name=collection_name, points=points)
        print(f"Upserted {min(i + batch_size, len(chunks))}/{len(chunks)} chunks")

    print("Done.")