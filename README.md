# AgentForge.JT

**A Python AI agent that reads job posts and helps you apply, built one part at a time.**

AgentForge.JT is a step-by-step project series from [JT Dev](https://jayanttripathy.com). We build a real AI agent in Python with the [OpenAI Agents SDK](https://github.com/openai/openai-agents-python): it fetches a job posting, reads your resume, gives you a skills-gap report and drafts a tailored cover letter.

> The agent never applies, emails or submits anything on its own. It reads and drafts. You decide what to send.

## The series

| Part | Topic | Folder | Blog post |
|---|---|---|---|
| 01 | What is an AI agent & why it matters | [`part-01`](part-01) | [Read Part 1](https://jayanttripathy.com/what-is-an-ai-agent-python/) |
| 02 | Your first AI agent in Python (OpenAI or free with Ollama) | [`part-02`](part-02) | [Read Part 2](https://jayanttripathy.com/first-ai-agent-python-openai-agents-sdk/) |
| 03 | Giving the agent tools (fetch a job, read your resume PDF, save a report) | [`part-03`](part-03) | [Read Part 3](https://jayanttripathy.com/ai-agent-tools-python-openai-agents-sdk/) |
| 04 | Structured output with Pydantic (typed JobMatch, proof checked in code, cover letter) | [`part-04`](part-04) | [Read Part 4](https://jayanttripathy.com/structured-output-python-ai-agent-pydantic/) |
| 05 | Guardrails & memory (input, tool and output guardrails, prompt-injection block, SQLite job memory) | [`part-05`](part-05) | [Read Part 5](https://jayanttripathy.com/ai-agent-guardrails-memory-python/) |
| 06 | Run it free with a local model & add a UI | `part-06` | Coming soon |

Each `part-XX` folder holds the **complete, working code up to that part**, so you can start from any part:

```bash
git clone https://github.com/JayantTripathy/AgentForge.JT
cd AgentForge.JT/part-02
```

## What you need

- Python 3.10 or newer (3.12 or 3.13 recommended)
- An OpenAI API key, or [Ollama](https://ollama.com) for a free local model (both work from Part 2)
- Your resume as a PDF, or the sample resume included in the repo

## Tech stack

Python · OpenAI Agents SDK · Pydantic · Ollama · Streamlit

## Follow along

- Project page: https://jayanttripathy.com/my-project/
- YouTube: JT Dev
- Blog: https://jayanttripathy.com

## License

MIT, see [LICENSE](LICENSE).
