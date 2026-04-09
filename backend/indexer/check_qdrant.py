from qdrant_client import QdrantClient
import os
from dotenv import load_dotenv

load_dotenv("../.env")

qdrant = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

info = qdrant.get_collection("faultline")
print(f"Total vectors: {info.points_count}")