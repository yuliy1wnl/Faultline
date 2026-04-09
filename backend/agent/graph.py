import os
from dotenv import load_dotenv
from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, END
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from agent.parser import parse_traceback, TracebackInfo
from agent.retriever import retrieve

load_dotenv("../.env")

llm = AzureChatOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version="2024-02-01",
    temperature=0
)

# ── State ──────────────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    traceback: str
    traceback_info: Optional[TracebackInfo]
    retrieved_chunks: List[dict]
    extra_query: Optional[str]
    analysis: Optional[str]
    needs_more_context: bool
    iterations: int
    collection_name: str


# ── Nodes ──────────────────────────────────────────────────────────────────────

def parse_node(state: AgentState) -> AgentState:
    print(">> Parsing traceback...")
    info = parse_traceback(state["traceback"])
    return {**state, "traceback_info": info}

def retrieve_node(state: AgentState) -> AgentState:
    print(">> Retrieving relevant chunks...")
    chunks = retrieve(
        state["traceback_info"],
        collection_name=state["collection_name"],
        extra_query=state.get("extra_query")
    )
    existing = state.get("retrieved_chunks", [])
    seen = {c["content"] for c in existing}
    new_chunks = [c for c in chunks if c["content"] not in seen]
    return {**state, "retrieved_chunks": existing + new_chunks}


def analyze_node(state: AgentState) -> AgentState:
    print(">> Analyzing...")
    iterations = state.get("iterations", 0)

    chunks = state["retrieved_chunks"]
    info = state["traceback_info"]

    context = "\n\n".join([
        f"File: {c['file_path']} | {c['chunk_type']} | {c['name']} | lines {c['start_line']}-{c['end_line']}\n{c['content']}"
        for c in chunks
    ])

    system_prompt = """You are an expert Python debugger.
You are given a traceback and relevant code chunks from the codebase.
Your job is to:
1. Identify the root cause of the error
2. Point to the exact file and line number
3. Explain why the error is happening
4. Suggest a concrete fix

Be direct and precise. Do not ramble. Do not explain what the error type means generally.
If you don't have enough context to localize the bug, say exactly what you need to look at next.
Format your response as:
ROOT CAUSE: <one sentence>
LOCATION: <file> line <number>
EXPLANATION: <2-3 sentences max>
FIX: <concrete code or action>
NEEDS MORE CONTEXT: <yes/no> - if yes, specify what to search for next in one sentence"""

    user_prompt = f"""Traceback:
{state['traceback']}

Relevant code chunks:
{context}"""

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ])

    analysis = response.content
    print(f"\nAnalysis:\n{analysis}\n")

    # Check if agent needs more context
    needs_more = "needs more context: yes" in analysis.lower() or \
                 "needs more context: yes" in analysis.replace("`", "").lower()
    extra_query = None

    if needs_more:
        for line in analysis.split("\n"):
            if "needs more context: yes" in line.lower():
                parts = line.split("-", 1)
                if len(parts) > 1:
                    # Take only first 5 words of the extra query
                    extra_query = " ".join(parts[1].strip().split()[:5])

    return {
        **state,
        "analysis": analysis,
        "needs_more_context": needs_more,
        "extra_query": extra_query,
        "iterations": iterations + 1
    }


def should_continue(state: AgentState) -> str:
    print(f">> needs_more_context: {state['needs_more_context']}, iterations: {state['iterations']}")
    if state["needs_more_context"] and state["iterations"] < 3:
        return "retrieve"
    return "end"


# ── Graph ──────────────────────────────────────────────────────────────────────

def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("parse", parse_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("analyze", analyze_node)

    graph.set_entry_point("parse")
    graph.add_edge("parse", "retrieve")
    graph.add_edge("retrieve", "analyze")
    graph.add_conditional_edges("analyze", should_continue, {
        "retrieve": "retrieve",
        "end": END
    })

    return graph.compile()


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    sample_traceback = """
Traceback (most recent call last):
  File "main.py", line 23, in <module>
    result = process_data(df)
  File "utils.py", line 45, in process_data
    return df.groupby(column).mean()
KeyError: 'age'
"""

    app = build_graph()
    result = app.invoke({
        "traceback": sample_traceback,
        "traceback_info": None,
        "retrieved_chunks": [],
        "extra_query": None,
        "analysis": None,
        "needs_more_context": False,
        "iterations": 0
    })

    print("\n== FINAL ANALYSIS ==")
    print(result["analysis"])