# Part 04: Structured output with Pydantic

In Part 03 the agent wrote a free-text report. Now it returns a **typed `JobMatch` object** (a Pydantic model), and our own Python code checks it and saves the files:

- every matched skill must quote **proof from your resume**, and `report.py` checks the quote is really there
- Python (not the model) works out the **match score**
- you get `output/job-match.md`, `output/cover-letter.md` and `output/job-match.json`

Blog post: https://jayanttripathy.com/structured-output-python-ai-agent-pydantic/

## Files

| File | What it is |
|---|---|
| `agent.py` | The agent with `output_type=JobMatch`, and the run |
| `job_match.py` | The Pydantic models: `JobMatch`, `MatchedSkill`, `MissingSkill` |
| `report.py` | Checks the proof, works out the score, writes the three files |
| `tools.py` | The two tools: `fetch_job_post`, `read_resume` |
| `local_model.py` | Runs the agent free on Ollama: tools first, JSON last, one tool at a time |
| `step_log.py` | Prints a timed line for every step |
| `sample_job.txt` | A sample job posting (fictional) |
| `sample_resume.pdf` | A sample resume (fictional person) |

## Run it

```bash
cd part-04
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env      # macOS/Linux: cp .env.example .env
# open .env and EITHER paste your OpenAI API key
# OR set USE_OLLAMA=true after: ollama pull llama3.2:3b  (best on a laptop without a GPU)
python agent.py
```

Use your own job and resume:

```bash
python agent.py https://example.com/some-job-page my_resume.pdf
```

Put your resume PDF in the `part-04` folder first. The tools only read files inside this folder and only write into `output/`.

Next: **Part 05, Guardrails & memory** (safety rules, and remembering the jobs you have checked).
