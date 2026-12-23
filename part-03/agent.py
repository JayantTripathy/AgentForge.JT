"""AgentForge.JT - Part 3: give the agent tools (OpenAI, or free with Ollama)."""
import os
import sys

from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, set_tracing_disabled
from agents.items import ToolCallItem

from tools import fetch_job_post, read_resume, save_file

load_dotenv()  # reads settings from the .env file next to this script

if os.getenv("USE_OLLAMA", "false").lower() == "true":
    set_tracing_disabled(True)  # the trace viewer is part of the OpenAI dashboard
    ollama = AsyncOpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    model = OpenAIChatCompletionsModel(model=os.getenv("OLLAMA_MODEL", "qwen3:4b"), openai_client=ollama)
elif os.getenv("OPENAI_API_KEY"):
    model = None  # use the SDK's default OpenAI model
else:
    sys.exit("No model configured. Add OPENAI_API_KEY to .env, or set USE_OLLAMA=true to run free with Ollama.")

job_coach = Agent(
    name="AgentForge Job Coach",
    instructions=(
        "You help developers apply for jobs. "
        "Step 1: call fetch_job_post to get the job posting. "
        "Step 2: call read_resume to get the candidate's resume. "
        "Step 3: compare them and write a Markdown report with three sections: "
        "'Role' (one sentence), 'Skills you already have', 'Skills to learn or highlight'. "
        "Only use facts from the posting and the resume. Never invent details. "
        "Step 4: call save_file to save the report as job-match.md. "
        "Then reply with a two-line summary."
    ),
    tools=[fetch_job_post, read_resume, save_file],
    model=model,
)

job = sys.argv[1] if len(sys.argv) > 1 else "sample_job.txt"
resume = sys.argv[2] if len(sys.argv) > 2 else "sample_resume.pdf"

result = Runner.run_sync(job_coach, f"Job posting: {job}\nResume file: {resume}", max_turns=10)

for item in result.new_items:  # show which tools the agent decided to call
    if isinstance(item, ToolCallItem):
        print(f"  tool called -> {item.raw_item.name}")
print()
print(result.final_output)
