"""
MIDDLEWARE: REQUEST AND RESPONSE SHAPES

Pydantic checks every request before it reaches the matcher.
Wrong or missing values are rejected with a clear message (HTTP 422),
so the matcher never sees bad data.
These classes also produce the interactive docs at http://localhost:8000/docs
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator

from .options import STATES

Category = Literal["General", "EWS", "OBC", "SC", "ST"]
Gender = Literal["Female", "Male", "Other"]
CourseLevel = Literal["Class 9-10", "Class 11-12", "Diploma", "UG", "PG", "PhD"]
Stream = Literal["Engineering", "Medical", "Science", "Commerce", "Arts", "Other"]
Lang = Literal["en", "hi", "mr"]


class Profile(BaseModel):
    """What the student types into the form."""
    state: str = Field(examples=["Maharashtra"])
    income: int = Field(ge=0, le=100_000_000, description="Annual family income in rupees", examples=[180000])
    category: Category = Field(examples=["SC"])
    minority: bool = False
    gender: Gender = Field(examples=["Female"])
    pwd: bool = Field(False, description="Disability of 40% or more")
    course_level: CourseLevel = Field(examples=["UG"])
    stream: Stream = Field("Other", examples=["Engineering"])
    marks: float = Field(ge=0, le=100, description="Previous exam marks in percent", examples=[82])
    first_year: bool = Field(False, description="In the first year of the current course")

    @field_validator("state")
    @classmethod
    def state_must_be_known(cls, v):
        if v not in STATES:
            raise ValueError("Pick a state from the list")
        return v


class MatchRequest(BaseModel):
    profile: Profile
    lang: Lang = "en"


class SchemeCard(BaseModel):
    scheme_id: str
    name: str
    summary: str
    amount: str
    notes: str
    provider_type: str
    provider_name: str
    deadline: Optional[str]
    status: Literal["open", "closing_soon", "closed", "check_portal"]
    apply_url: str
    source_url: str
    last_verified: str
    documents: List[str]
    reasons: List[str] = []
    failed_reason: Optional[str] = None


class MatchResponse(BaseModel):
    count: int
    matches: List[SchemeCard]
    near_misses: List[SchemeCard]
    checklist: List[str]
