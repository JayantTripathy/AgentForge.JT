"""AgentForge.JT - Part 4: the typed result our agent must return (a Pydantic model)."""
from pydantic import BaseModel, Field


class MatchedSkill(BaseModel):
    skill: str = Field(description="A skill the job asks for, such as Python or PostgreSQL")
    evidence: str = Field(description="Words copied exactly from the resume that prove this skill")


class MissingSkill(BaseModel):
    skill: str = Field(description="A skill the job asks for that the resume does not show")
    how_to_learn: str = Field(description="One short, practical way to learn or show this skill")


class JobMatch(BaseModel):
    job_title: str
    company: str
    matched_skills: list[MatchedSkill]
    missing_skills: list[MissingSkill]
    cover_letter: str = Field(description="A short cover letter, 120 to 180 words, using only facts from the resume")
