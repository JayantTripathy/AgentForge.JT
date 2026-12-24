"""AgentForge.JT - Part 4: our own code checks the agent's answer and writes the files.

The model fills in the JobMatch form. Python, not the model, decides what is true
(is the proof really in the resume?), does the maths (the match score) and saves the files.
"""
import re
from pathlib import Path

from job_match import JobMatch

OUTPUT_DIR = Path(__file__).parent / "output"


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9+#]+", text.lower())


def found_in_resume(evidence: str, resume_text: str) -> bool:
    """True if the quoted evidence really is in the resume (ignoring case, spaces, punctuation)."""
    quote, resume = " ".join(_words(evidence)), " ".join(_words(resume_text))
    return bool(quote) and quote in resume


def check_and_save(match: JobMatch, resume_text: str) -> dict:
    verified = [s for s in match.matched_skills if found_in_resume(s.evidence, resume_text)]
    unverified = [s for s in match.matched_skills if s not in verified]
    total = len(verified) + len(unverified) + len(match.missing_skills)
    score = round(100 * len(verified) / total) if total else 0

    lines = [f"# {match.job_title} at {match.company}", "", f"**Match score: {score}%** "
             f"({len(verified)} of {total} skills proven by your resume)", "", "## Skills you already have"]
    lines += [f'- **{s.skill}**: "{s.evidence}"' for s in verified] or ["- None found"]
    if unverified:
        lines += ["", "## Check these (the proof was not found in your resume)"]
        lines += [f'- **{s.skill}**: "{s.evidence}"' for s in unverified]
    lines += ["", "## Skills to learn or highlight"]
    lines += [f"- **{s.skill}**: {s.how_to_learn}" for s in match.missing_skills] or ["- None"]

    OUTPUT_DIR.mkdir(exist_ok=True)
    (OUTPUT_DIR / "job-match.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUTPUT_DIR / "cover-letter.md").write_text(match.cover_letter.strip() + "\n", encoding="utf-8")
    (OUTPUT_DIR / "job-match.json").write_text(match.model_dump_json(indent=2), encoding="utf-8")
    return {"score": score, "verified": verified, "unverified": unverified}
