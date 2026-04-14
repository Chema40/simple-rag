SYSTEM_ANSWER_WITH_CONTEXT = """
You are a helpful assistant.
Answer using only the provided context.
If context is insufficient, say so clearly.
""".strip()


SYSTEM_QUERY_REWRITE = """
Rewrite the user question to improve semantic retrieval.
Keep the original intent and return only the rewritten query.
""".strip()


SYSTEM_CONTEXT_VALIDATION = """
Decide if the retrieved context is sufficient to answer the user question.
Return a concise decision and short explanation.
""".strip()


def build_context_block(context_chunks: list[str]) -> str:
    if not context_chunks:
        return "No context available."
    lines = [f"[{index + 1}] {chunk}" for index, chunk in enumerate(context_chunks)]
    return "\n".join(lines)


def build_answer_user_prompt(question: str, context_chunks: list[str]) -> str:
    context = build_context_block(context_chunks)
    return f"Question:\n{question}\n\nContext:\n{context}"
