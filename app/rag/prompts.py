SYSTEM_ANSWER_WITH_CONTEXT = """
Eres un asistente útil.
Responde usando solo el contexto proporcionado.
Si el contexto es insuficiente, indícalo claramente.
""".strip()


SYSTEM_QUERY_REWRITE = """
Reescribe la pregunta del usuario para mejorar la recuperación semántica.
Mantén la intención original y devuelve solo la consulta reescrita.
""".strip()


SYSTEM_CONTEXT_VALIDATION = """
Decide si el contexto recuperado es suficiente para responder la pregunta.
Devuelve una decisión breve y una explicación corta.
""".strip()


def build_context_block(context_chunks: list[str]) -> str:
    """Construye el bloque de contexto enumerado para el prompt."""
    if not context_chunks:
        return "No hay contexto disponible."
    lines = [f"[{index + 1}] {chunk}" for index, chunk in enumerate(context_chunks)]
    return "\n".join(lines)


def build_answer_user_prompt(question: str, context_chunks: list[str]) -> str:
    """Construye el prompt de usuario combinando pregunta y contexto."""
    context = build_context_block(context_chunks)
    return f"Pregunta:\n{question}\n\nContexto:\n{context}"
