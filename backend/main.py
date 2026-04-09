import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

from agent.graph import build_graph
from indexer.cloner import clone_repo
from indexer.chunker import ASTChunker
from indexer.embedder import embed_chunks, create_collection, get_collection_name, qdrant
from indexer.registry import is_indexed, mark_indexed, remove_indexed
import shutil

app = FastAPI(title="Faultline", description="Bug localization agent for public Python repos")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

graph = build_graph()


class IndexRequest(BaseModel):
    github_url: str


class AnalyzeRequest(BaseModel):
    traceback: str
    github_url: str


class AnalyzeResponse(BaseModel):
    analysis: str
    iterations: int


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/index")
def index_repo(request: IndexRequest):
    repo_path = None
    try:
        if is_indexed(request.github_url):
            return {"status": "already_indexed", "chunks": 0}

        collection_name = get_collection_name(request.github_url)

        print(f"Cloning {request.github_url}...")
        repo_path = clone_repo(request.github_url)

        print("Chunking...")
        chunker = ASTChunker()
        chunks = chunker.chunk_repo(repo_path)

        print("Embedding and storing...")
        embed_chunks(chunks, collection_name)

        mark_indexed(request.github_url)
        return {"status": "indexed", "chunks": len(chunks)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if repo_path and os.path.exists(repo_path):
            shutil.rmtree(repo_path)
            print(f"Cleaned up {repo_path}")

@app.post("/reindex")
def reindex_repo(request: IndexRequest):
    repo_path = None
    try:
        collection_name = get_collection_name(request.github_url)

        # Delete existing collection if it exists
        existing = [c.name for c in qdrant.get_collections().collections]
        if collection_name in existing:
            qdrant.delete_collection(collection_name)
            print(f"Deleted collection {collection_name}")

        # Remove from registry
        remove_indexed(request.github_url)

        # Re-index
        print(f"Cloning {request.github_url}...")
        repo_path = clone_repo(request.github_url)

        print("Chunking...")
        chunker = ASTChunker()
        chunks = chunker.chunk_repo(repo_path)

        print("Embedding and storing...")
        embed_chunks(chunks, collection_name)

        mark_indexed(request.github_url)
        return {"status": "reindexed", "chunks": len(chunks)}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if repo_path and os.path.exists(repo_path):
            shutil.rmtree(repo_path)


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest):
    try:
        collection_name = get_collection_name(request.github_url)
        result = graph.invoke({
            "traceback": request.traceback,
            "traceback_info": None,
            "retrieved_chunks": [],
            "extra_query": None,
            "analysis": None,
            "needs_more_context": False,
            "iterations": 0,
            "collection_name": collection_name
        })
        return AnalyzeResponse(
            analysis=result["analysis"],
            iterations=result["iterations"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))