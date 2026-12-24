"""AgentForge.JT - Part 3: give the agent tools (OpenAI, or free with Ollama)."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from agents import Agent, Runner, enable_verbose_stdout_logging
from agents.items import ToolCallItem

from tools import fetch_job_post, read_resume, save_file
from local_model import ollama_model, ollama_run_config
from step_log import StepLog

# Read the .env next to this script; override=True so it wins over Windows variables.
load_dotenv(Path(__file__).with_name(".env"), override=True)
if os.getenv("AGENT_VERBOSE", "false").lower() == "true":
    enable_verbose_stdout_logging()  # full SDK debug log

using_ollama = os.getenv("USE_OLLAMA", "false").lower() == "true"
if using_ollama:
    model, settings, model_name = ollama_model()  # free, local (see local_model.py)
elif os.getenv("OPENAI_API_KEY"):
    model, settings, model_name = None, None, "OpenAI default model"
else:
    sys.exit("No model configured. Add OPENAI_API_KEY to .env, or set USE_OLLAMA=true to run free with Ollama.")

job_coach = Agent(
    name="AgentForge Job Coach",
    instructions="""You help developers apply for jobs. Do these steps in order.
Call only ONE tool per reply, then wait for its result.
1. Call fetch_job_post with the exact job posting name the user gave.
2. Call read_resume with the exact resume file name the user gave.
3. After reading both, call save_file with file_name="job-match.md" and content set to a full
   Markdown report with exactly three sections, each with real details under its heading:
## Role
## Skills you already have
## Skills to learn or highlight
4. Reply with a two-line summary.
Only use facts from the posting and the resume.""",
    tools=[fetch_job_post, read_resume, save_file],
    model=model,
    **({"model_settings": settings} if settings else {}),
)

job = sys.argv[1] if len(sys.argv) > 1 else "sample_job.txt"
resume = sys.argv[2] if len(sys.argv) > 2 else "sample_resume.pdf"
print(f"Model: {model_name} | job: {job} | resume: {resume}\n", flush=True)

log = StepLog(model_name)
result = Runner.run_sync(
    job_coach,
    f"Job posting: {job}\nResume file: {resume}",
    max_turns=10,
    hooks=log,
    run_config=ollama_run_config(lambda: log.saved) if using_ollama else None,
)

print()
tools_called = [item.raw_item.name for item in result.new_items if isinstance(item, ToolCallItem)]
for name in tools_called:  # which tools the agent decided to call
    print(f"  tool called -> {name}")
if not log.saved:
    print("\nWARNING: no report was saved. Run it again, or try another model.")
print(f"\nFinished in {log.elapsed():.1f}s\n")
print(result.final_output)
