import re


import os
KNOWLEDGE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge_base.txt")


def load_knowledge_chunks() -> list[str]:
    """Load the knowledge base and split it into chunks (by section)."""
    with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    # Split by double newlines (each section = one chunk)
    chunks = [c.strip() for c in content.split("\n\n") if c.strip()]
    return chunks


def search_knowledge(query: str, top_k: int = 2) -> list[str]:
    """Simple keyword-based search over the knowledge base.

    Scores each chunk by the number of matching words with the query.
    """
    chunks = load_knowledge_chunks()
    query_words = set(re.findall(r"\w+", query.lower()))

    scored_chunks = []
    for chunk in chunks:
        chunk_words = set(re.findall(r"\w+", chunk.lower()))
        score = len(query_words & chunk_words)
        if score > 0:
            scored_chunks.append((score, chunk))

    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    top_chunks = [chunk for score, chunk in scored_chunks[:top_k]]

    return top_chunks


def get_context_for_query(query: str) -> str:
    """Return formatted context string to inject into the prompt."""
    chunks = search_knowledge(query)
    if not chunks:
        return ""

    context = "\n\n--- Relevant knowledge base excerpts ---\n"
    for chunk in chunks:
        context += f"\n{chunk}\n"
    context += "--- End of excerpts ---\n"

    return context