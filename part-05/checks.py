"""AgentForge.JT - Part 5: small, plain-Python checks shared by the guardrails and the report."""
import re
from dataclasses import dataclass

# Short words that don't tell us anything about a skill or a job.
_IGNORE = {"and", "or", "the", "a", "an", "of", "in", "with", "for", "to", "basic", "good",
           "api", "apis", "skills", "experience", "knowledge", "developer", "development",
           "software", "labs", "inc", "ltd", "llc", "technologies", "solutions", "company", "pvt"}


@dataclass
class JobRun:
    """What the tools read during one run. The guardrails and the report check the answer against it."""
    job_text: str = ""
    resume_text: str = ""


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9+#]+", text.lower())


def found_in(quote: str, text: str, whole_words: bool = False) -> bool:
    """True if the quote really is in the text (ignoring case, spaces and punctuation).
    PDF text often glues words together ("Riya SharmaJunior"), so proof checks match
    loosely. Skill checks use whole_words=True, so "ORM" doesn't match "platform"."""
    q, t = " ".join(words(quote)), " ".join(words(text))
    if whole_words:
        q, t = f" {q} ", f" {t} "
    return bool(q.strip()) and q in t


def skill_in(skill: str, text: str) -> bool:
    """True if the text mentions the skill: the whole name, or all of its main words.
    "REST APIs" matches a job that says "REST"; "Machine Learning" doesn't match "a yearly learning budget"."""
    if found_in(skill, text, whole_words=True):
        return True
    text_words = set(words(text))
    main = [w for w in words(skill) if w not in _IGNORE and len(w) > 1]
    return bool(main) and all(w in text_words for w in main)
