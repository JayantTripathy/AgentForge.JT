# Part 02: Your first AI agent in Python

A ~40-line agent (OpenAI, or free with Ollama) that reads a job posting and returns the role, the top 5 skills and three interview questions.

Blog post: https://jayanttripathy.com/first-ai-agent-python-openai-agents-sdk/

## Run it

```bash
cd part-02
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env      # macOS/Linux: cp .env.example .env
# open .env and EITHER paste your OpenAI API key
# OR set USE_OLLAMA=true after: ollama pull llama3.2:3b
python agent.py
```

Try your own job: replace the text in `sample_job.txt` with any job posting.

Next: **Part 03, Giving the agent tools** (fetch a real job page, read your resume PDF, save the result).
