"""AgentForge.JT - Part 5: memory. Every job you check is saved in a small SQLite database.

SQLite comes with Python, so there is nothing to install. The file is memory/jobs.db.
"""
import json
import sqlite3
from collections import Counter
from datetime import datetime
from pathlib import Path

DB = Path(__file__).parent / "memory" / "jobs.db"


class JobMemory:
    def __init__(self, path: Path = DB):
        path.parent.mkdir(exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY, checked_at TEXT, source TEXT, resume TEXT,
            job_title TEXT, company TEXT, score INTEGER, proven TEXT, missing TEXT)""")

    def last_check(self, job_title: str, company: str):
        """The last time this job (same title and company) was checked, or None."""
        return self.db.execute(
            "SELECT checked_at, score FROM jobs WHERE lower(job_title)=lower(?) AND lower(company)=lower(?) "
            "ORDER BY id DESC LIMIT 1", (job_title, company)).fetchone()

    def remember(self, source, resume, job_title, company, score, proven, missing):
        self.db.execute(
            "INSERT INTO jobs (checked_at, source, resume, job_title, company, score, proven, missing) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M"), source, resume, job_title, company, score,
             json.dumps(proven), json.dumps(missing)))
        self.db.commit()

    def history(self):
        return self.db.execute(
            "SELECT checked_at, job_title, company, score FROM jobs ORDER BY id DESC").fetchall()

    def skills_to_learn(self, top: int = 5):
        """The skills missing most often across all the jobs you checked (each job counted once)."""
        rows = self.db.execute(
            "SELECT missing FROM jobs WHERE id IN (SELECT max(id) FROM jobs GROUP BY lower(job_title), lower(company))")
        counts, names = Counter(), {}
        for (missing,) in rows:
            for skill in {s.strip() for s in json.loads(missing)}:
                counts[skill.lower()] += 1
                names.setdefault(skill.lower(), skill)  # keep the spelling: "FastAPI", not "Fastapi"
        return [(names[key], count) for key, count in counts.most_common(top)]
