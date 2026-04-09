import os
from dataclasses import dataclass
from typing import List
from tree_sitter import Language, Parser
import tree_sitter_python as tspython


@dataclass
class Chunk:
    content: str
    file_path: str
    chunk_type: str  # "function", "class", "block"
    name: str
    start_line: int
    end_line: int


class ASTChunker:
    def __init__(self, max_chunk_lines: int = 80, fallback_chunk_lines: int = 40):
        self.max_chunk_lines = max_chunk_lines
        self.fallback_chunk_lines = fallback_chunk_lines
        self.parser = Parser(Language(tspython.language()))

    def chunk_file(self, file_path: str, relative_path: str) -> List[Chunk]:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        chunks = self._chunk_with_ast(content, relative_path)
        if chunks:
            return chunks
        return self._chunk_by_lines(content, relative_path)

    def chunk_repo(self, repo_dir: str) -> List[Chunk]:
        all_chunks = []
        for root, _, files in os.walk(repo_dir):
            for file in files:
                if not file.endswith(".py"):
                    continue
                abs_path = os.path.join(root, file)
                relative_path = os.path.relpath(abs_path, repo_dir)
                chunks = self.chunk_file(abs_path, relative_path)
                all_chunks.extend(chunks)
        print(f"Total chunks: {len(all_chunks)}")
        return all_chunks

    def _chunk_with_ast(self, content: str, relative_path: str) -> List[Chunk]:
        chunks = []
        source = content.encode("utf-8")
        tree = self.parser.parse(source)
        lines = content.split("\n")
        node_types = ["function_definition", "class_definition"]

        def extract_name(node) -> str:
            for child in node.children:
                if child.type == "identifier":
                    return child.text.decode("utf-8")
            return "unknown"

        def visit(node):
            if node.type in node_types:
                start_line = node.start_point[0]
                end_line = node.end_point[0]

                if end_line - start_line > self.max_chunk_lines:
                    if "class" in node.type:
                        header = "\n".join(lines[start_line:start_line + 10])
                        chunks.append(Chunk(
                            content=header,
                            file_path=relative_path,
                            chunk_type="class",
                            name=extract_name(node),
                            start_line=start_line + 1,
                            end_line=start_line + 10
                        ))
                    for child in node.children:
                        visit(child)
                    return

                chunks.append(Chunk(
                    content="\n".join(lines[start_line:end_line + 1]),
                    file_path=relative_path,
                    chunk_type="class" if "class" in node.type else "function",
                    name=extract_name(node),
                    start_line=start_line + 1,
                    end_line=end_line + 1
                ))
            else:
                for child in node.children:
                    visit(child)

        visit(tree.root_node)
        return chunks

    def _chunk_by_lines(self, content: str, relative_path: str) -> List[Chunk]:
        chunks = []
        lines = content.split("\n")
        step = self.fallback_chunk_lines

        for i in range(0, len(lines), step):
            block = "\n".join(lines[i:i + step]).strip()
            if not block:
                continue
            chunks.append(Chunk(
                content=block,
                file_path=relative_path,
                chunk_type="block",
                name=f"block_{i}",
                start_line=i + 1,
                end_line=min(i + step, len(lines))
            ))
        return chunks


if __name__ == "__main__":
    from cloner import clone_repo
    repo_path = clone_repo("https://github.com/tiangolo/fastapi")
    chunker = ASTChunker()
    chunks = chunker.chunk_repo(repo_path)
    for chunk in chunks[:5]:
        print(f"{chunk.file_path} | {chunk.chunk_type} | {chunk.name} | lines {chunk.start_line}-{chunk.end_line}")
        print(chunk.content[:200])
        print("---")