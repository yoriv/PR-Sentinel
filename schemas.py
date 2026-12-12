from enum import Enum
from typing import TypedDict
from pydantic import BaseModel, Field

class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    WARNING = "WARNING"

class Finding(BaseModel):
    file_path: str = Field(
        description = "Repository-relative file path"
    )

    line_number: int = Field(
        ge=1,
        description="Line number in the changed file"
    )

    severity: Severity

    issue_explain: str = Field(
        min_length = 10,
        description = "Explain the concrete bug or vulnerability"
    )    

    suggested_fix_code: str = Field(
        description="Suggested corrected code"
    )

    confidance: float = Field(
        ge=0.0,
        le=1.0,
        description="Confidance that is a genuine issue"
    )

class ReviewResult(BaseModel):
    findings: list[Finding] = Field(default_factory=list)

    summary: str = Field(
        description="Sort overall review summary"
    )

class AgentState(TypedDict, total=False):
    pr_number: int
    metadata: dict
    changed_files: list
    diff: str
    security_findings: list
    review_result: ReviewResult
    final_findings: list
    status: str    