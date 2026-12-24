"""AgentForge.JT - Part 2: your first AI agent in Python (OpenAI or free with Ollama)."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncOpenAI
from agents import Agent, Runner, OpenAIChatCompletionsModel, set_tracing_disabled

load_dotenv()  # reads settings from the .env file next to this script

USE_OLLAMA = os.getenv("USE_OLLAMA", "false").lower() == "true"

if USE_OLLAMA:
    # Free and local: talk to Ollama on your own machine instead of OpenAI.
    set_tracing_disabled(True)  # the trace viewer is part of the OpenAI dashboard
    ollama = AsyncOpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    model = OpenAIChatCompletionsModel(model=os.getenv("OLLAMA_MODEL", "llama3.2:3b"), openai_client=ollama)
elif os.getenv("OPENAI_API_KEY"):
    model = None  # use the SDK's default OpenAI model
else:
    sys.exit("No model configured. Add OPENAI_API_KEY to .env, or set USE_OLLAMA=true to run free with Ollama.")

job_coach = Agent(
    name="AgentForge Job Coach",
   instructions=(
        "You help developers apply for jobs. "
        "Read the job posting you are given and reply with exactly four sections: "
        "1) Role in one sentence, 2) Top 5 required skills as a bullet list, "
        "3) Three smart questions the candidate could ask in the interview, "
        "4) Red flags or unclear points in the posting. "
        "Only use facts from the posting. Never invent details."
    ),
    model=model,
)

job_post = Path(__file__).with_name("sample_job.txt").read_text(encoding="utf-8")

result = Runner.run_sync(job_coach, f"Here is the job posting:\n\n{job_post}")

print(result.final_output)
