# Part 03: Giving the agent tools

The agent from Part 02 can now **act**: it fetches a job posting (a web page or a local file), reads your resume (PDF or text), compares the two and saves a Markdown report to `output/job-match.md`.

Blog post: https://jayanttripathy.com/ai-agent-tools-python-openai-agents-sdk/

## Files

| File | What it is |
|---|---|
| `agent.py` | The agent, its instructions and the run |
| `tools.py` | The three tools: `fetch_job_post`, `read_resume`, `save_file` |
| `local_model.py` | Runs the agent free on Ollama, with two small fixes for small local models |
| `step_log.py` | Prints a timed line for every step, so you can see what the agent is doing |
| `sample_job.txt` | A sample job posting (fictional) |
| `sample_resume.pdf` | A sample resume (fictional person) |

## Run it

```bash
cd part-03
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

Put your resume PDF in the `part-03` folder first. The tools only read files inside this folder and only write into `output/`.

Next: **Part 04, Structured output** (a typed skills-gap report with Pydantic, and a tailored cover letter).
