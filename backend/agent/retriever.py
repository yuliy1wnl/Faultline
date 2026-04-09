import os
from dotenv import load_dotenv
from openai import AzureOpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from typing import List, Dict
from agent.parser import TracebackInfo

load_dotenv("../.env")

TOP_K = 5

azure_client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-02-01"
)

qdrant = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)
def create_payload_index():
    qdrant.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="file_path",
        field_schema="keyword"
    )
    print("Payload index created for file_path")

def embed_query(query: str) -> List[float]:
    response = azure_client.embeddings.create(
        input=[query],
        model=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")
    )
    return response.data[0].embedding


def retrieve(traceback_info: TracebackInfo, collection_name: str, extra_query: str = None) -> List[Dict]:
    query_parts = []

    if traceback_info.last_function and traceback_info.last_function != "<module>":
        query_parts.append(traceback_info.last_function)
    if traceback_info.error_type:
        query_parts.append(traceback_info.error_type)
    if traceback_info.error_message:
        query_parts.append(traceback_info.error_message)
    if extra_query:
        query_parts.append(extra_query)

    query = " ".join(query_parts)
    print(f"Querying: {query}")

    vector = embed_query(query)
    results = []

    if traceback_info.last_file:
        hits = qdrant.query_points(
            collection_name=collection_name,
            query=vector,
            query_filter=Filter(
                must=[FieldCondition(
                    key="file_path",
                    match=MatchValue(value=traceback_info.last_file)
                )]
            ),
            limit=TOP_K
        ).points
        results.extend(hits)

    hits = qdrant.query_points(
        collection_name=collection_name,
        query=vector,
        limit=TOP_K
    ).points
    results.extend(hits)

    seen = set()
    unique_results = []
    for hit in results:
        if hit.id not in seen:
            seen.add(hit.id)
            unique_results.append(hit.payload)

    return unique_results


if __name__ == "__main__":
    create_payload_index()
    from parser import parse_traceback

    sample = """
Traceback (most recent call last):
  File "main.py", line 23, in <module>
    result = process_data(df)
  File "utils.py", line 45, in process_data
    return df.groupby(column).mean()
KeyError: 'age'
"""
    info = parse_traceback(sample)
    chunks = retrieve(info)

    for i, chunk in enumerate(chunks):
        print(f"\n--- Result {i+1} ---")
        print(f"File: {chunk['file_path']} | {chunk['chunk_type']} | {chunk['name']} | lines {chunk['start_line']}-{chunk['end_line']}")
        print(chunk['content'][:300])