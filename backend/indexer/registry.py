import json
import os
from indexer.embedder import embed_chunks, create_collection, get_collection_name, qdrant
REGISTRY_FILE = os.path.join(os.path.dirname(__file__), "registry.json")


def is_indexed(github_url: str) -> bool:
    if not os.path.exists(REGISTRY_FILE):
        return False
    with open(REGISTRY_FILE, "r") as f:
        registry = json.load(f)
    return github_url in registry

def remove_indexed(github_url: str):
    if not os.path.exists(REGISTRY_FILE):
        return
    with open(REGISTRY_FILE, "r") as f:
        registry = json.load(f)
    registry = [url for url in registry if url != github_url]
    with open(REGISTRY_FILE, "w") as f:
        json.dump(registry, f)

def mark_indexed(github_url: str):
    registry = []
    if os.path.exists(REGISTRY_FILE):
        with open(REGISTRY_FILE, "r") as f:
            registry = json.load(f)
    if github_url not in registry:
        registry.append(github_url)
    with open(REGISTRY_FILE, "w") as f:
        json.dump(registry, f)
    print(f"DEBUG registry saved: {registry}")
