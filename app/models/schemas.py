from pydantic import BaseModel, Field


class BusinessBrief(BaseModel):
    business_name: str
    industry: str
    location: str
    usp: str
    audience: str
    existing_customers_say: str


class Positioning(BaseModel):
    audience: str
    value_prop: str
    tone: str
    required_claims: list[str] = Field(default_factory=list)


class CTA(BaseModel):
    cta_label: str
    urgency_line: str
