# Part 05: Guardrails and memory

Part 04 gave us a typed `JobMatch`. Part 05 adds **checks the agent can't skip** and **memory**:

| Guardrail | When it runs | What it stops |
|---|---|---|
| `check_request` (input) | before the model starts | a missing job or resume file, or the job and resume swapped |
| `no_hidden_instructions` (tool) | on the job posting text, before the model sees it | pages that hide orders for AI agents ("ignore previous instructions...") |
| `check_match` (output) | on the final answer | answers made up without real job or resume text, or about a company that isn't in the job posting |

The report now also checks the **job side**: a skill only counts if the job asks for it. Skills the job never mentions are listed separately and left out of the score.

**Memory:** every job you check is saved in `memory/jobs.db` (SQLite, built into Python). Check the same job again and you see the old score next to the new one.

```bash
python agent.py --history
```

lists every job you checked and the **skills to learn next**: the ones missing in the most jobs.

All guardrails are plain Python: no extra AI calls, so they are free, instant and work the same with OpenAI or Ollama.

Blog post: https://jayanttripathy.com/ai-agent-guardrails-memory-python/

## Files

| File | What it is |
|---|---|
| `agent.py` | The agent with `input_guardrails`, `output_guardrails`, memory and `--history` |
| `guardrails.py` | The three guardrails |
| `checks.py` | `JobRun` (what the tools read) and the small text checks |
| `memory.py` | `JobMemory`: SQLite job history and skills to learn |
| `report.py` | Checks the proof and the job side, works out the score, writes the files |
| `tools.py` | `fetch_job_post` (with the tool guardrail) and `read_resume` |
| `job_match.py`, `local_model.py`, `step_log.py` | Same as Part 04 |

## Run it

```bash
cd part-05
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy ..\part-04\.env .env      # macOS/Linux: cp ../part-04/.env .env
python agent.py
python agent.py --history
```

Next: **Part 06, run it free and add a web UI**.
