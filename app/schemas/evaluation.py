from pydantic import BaseModel, Field


class EvaluationCaseItem(BaseModel):
    case_id: str = Field(min_length=1)
    question: str = Field(min_length=1)
    expected_answer: str | None = Field(default=None)
    should_have_context: bool = Field(default=True)


class EvaluationResultItem(BaseModel):
    case_id: str = Field(min_length=1)
    relevance_score: float = Field(ge=0.0, le=1.0)
    groundedness_score: float = Field(ge=0.0, le=1.0)
    had_enough_context: bool
    passed: bool
    notes: str | None = Field(default=None)


class EvaluationSummaryResponse(BaseModel):
    total_cases: int = Field(ge=0)
    avg_relevance: float = Field(ge=0.0, le=1.0)
    avg_groundedness: float = Field(ge=0.0, le=1.0)
    pass_rate: float = Field(ge=0.0, le=1.0)
    results: list[EvaluationResultItem] = Field(default_factory=list)
