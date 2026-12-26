"""AgentForge.JT - Part 5: our own code checks the agent's answer and writes the files.

New in Part 5: a skill only counts if the JOB asks for it too. Skills the job never
mentions (but the model listed anyway) are shown separately and left out of the score.
"""
from pathlib import Path

from checks import JobRun, found_in, skill_in
from job_match import JobMatch

OUTPUT_DIR = Path(__file__).parent / "output"


def check_and_save(match: JobMatch, run: JobRun) -> dict:
    asked = [s for s in match.matched_skills if skill_in(s.skill, run.job_text)]
    not_asked = [s for s in match.matched_skills if s not in asked]               # new in Part 5
    proven = [s for s in asked if found_in(s.evidence, run.resume_text)]
    unproven = [s for s in asked if s not in proven]
    missing = [s for s in match.missing_skills if skill_in(s.skill, run.job_text)]  # only real gaps

    total = len(proven) + len(unproven) + len(missing)
    score = round(100 * len(proven) / total) if total else 0

    lines = [f"# {match.job_title} at {match.company}", "", f"**Match score: {score}%** "
             f"({len(proven)} of {total} skills the job asks for are proven by your resume)", "",
             "## Skills you already have"]
    lines += [f'- **{s.skill}**: "{s.evidence}"' for s in proven] or ["- None found"]
    if unproven:
        lines += ["", "## Check these (the proof was not found in your resume)"]
        lines += [f'- **{s.skill}**: "{s.evidence}"' for s in unproven]
    lines += ["", "## Skills to learn or highlight"]
    lines += [f"- **{s.skill}**: {s.how_to_learn}" for s in missing] or ["- None"]
    if not_asked:
        lines += ["", "## Not asked for by this job (left out of the score)"]
        lines += [f"- {s.skill}" for s in not_asked]

    OUTPUT_DIR.mkdir(exist_ok=True)
    (OUTPUT_DIR / "job-match.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUTPUT_DIR / "cover-letter.md").write_text(match.cover_letter.strip() + "\n", encoding="utf-8")
    (OUTPUT_DIR / "job-match.json").write_text(match.model_dump_json(indent=2), encoding="utf-8")
    return {"score": score, "proven": proven, "unproven": unproven, "missing": missing, "not_asked": not_asked}
