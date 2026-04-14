from typing import Protocol

from app.rag.prompts import (
    SYSTEM_ANSWER_WITH_CONTEXT,
    SYSTEM_QUERY_REWRITE,
    build_answer_user_prompt,
)


class TextGenerationClient(Protocol):
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Return one text completion."""


class RuleBasedClient:
    """Local fallback generation client to keep the app runnable without network."""

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        del system_prompt
        return user_prompt


class OpenAIChatClient:
    """OpenAI chat-completions adapter with a simple generation interface."""

    def __init__(self, api_key: str, model: str) -> None:
        try:
            from openai import OpenAI
        except ImportError as error:
            raise RuntimeError("openai package is not installed") from error
        self._model = model
        self._client = OpenAI(api_key=api_key)

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.0,
        )
        return response.choices[0].message.content or ""


class LLMService:
    """Encapsulates LLM operations used by the assistant workflow."""

    def __init__(self, client: TextGenerationClient | None = None) -> None:
        self._client = client or RuleBasedClient()

    def rewrite_query(self, question: str) -> str:
        prompt = f"Pregunta original:\n{question}\n\nConsulta reescrita:"
        rewritten = self._client.generate(
            system_prompt=SYSTEM_QUERY_REWRITE,
            user_prompt=prompt,
        ).strip()
        return rewritten or question

    def answer_with_context(self, question: str, context_chunks: list[str]) -> str:
        user_prompt = build_answer_user_prompt(question=question, context_chunks=context_chunks)
        answer = self._client.generate(
            system_prompt=SYSTEM_ANSWER_WITH_CONTEXT,
            user_prompt=user_prompt,
        ).strip()
        return answer or self.insufficient_context_answer()

    def answer_without_rag(self, question: str) -> str:
        prompt = (
            "Responde al usuario de forma concisa. Si hay incertidumbre, indícalo.\n\n"
            f"Pregunta:\n{question}"
        )
        answer = self._client.generate(
            system_prompt="Eres un asistente conciso y honesto.",
            user_prompt=prompt,
        ).strip()
        return answer or "No tengo suficiente información para responder con confianza."

    def insufficient_context_answer(self) -> str:
        return (
            "No tengo suficiente contexto confiable en los documentos indexados para "
            "responder esta pregunta."
        )
