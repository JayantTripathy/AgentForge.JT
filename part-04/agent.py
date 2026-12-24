"""AgentForge.JT - Part 4: structured output with Pydantic (OpenAI, or free with Ollama)."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from agents import Agent, Runner, enable_verbose_stdout_logging
from agents.exceptions import AgentsException

from job_match import JobMatch
from tools import fetch_job_post, read_resume, resume_text
from report import check_and_save
from local_model import ollama_model
from step_log import StepLog

# Read the .env next to this script; override=True so it wins over Windows variables.
load_dotenv(Path(__file__).with_name(".env"), override=True)
if os.getenv("AGENT_VERBOSE", "false").lower() == "true":
    enable_verbose_stdout_logging()  # full SDK debug log

if os.getenv("USE_OLLAMA", "false").lower() == "true":
    model, settings, model_name = ollama_model()  # free, local (see local_model.py)
elif os.getenv("OPENAI_API_KEY"):
    model, settings, model_name = None, None, "OpenAI default model"
else:
    sys.exit("No model configured. Add OPENAI_API_KEY to .env, or set USE_OLLAMA=true to run free with Ollama.")

job_coach = Agent(
    name="AgentForge Job Coach",
    instructions="""You help developers apply for jobs. Do these steps in order.
Call only ONE tool per reply, then wait for its result.
1. Call fetch_job_post with the exact job posting the user gave.
2. Call read_resume with the exact resume file the user gave.
3. Fill in the result:
   - matched_skills: skills the job asks for that the resume shows. For each one,
     evidence must be a few words copied exactly from the resume.
   - missing_skills: skills the job asks for that the resume does not show.
   - cover_letter: 120 to 180 words, using only facts from the resume.
Never invent experience. If you are not sure, put the skill in missing_skills.""",
    tools=[fetch_job_post, read_resume],
    output_type=JobMatch,  # the agent must return this typed object, not free text
    model=model,
    **({"model_settings": settings} if settings else {}),
)

job = sys.argv[1] if len(sys.argv) > 1 else "sample_job.txt"
resume = sys.argv[2] if len(sys.argv) > 2 else "sample_resume.pdf"
print(f"Model: {model_name} | job: {job} | resume: {resume}\n", flush=True)

log = StepLog(model_name)
try:
    result = Runner.run_sync(job_coach, f"Job posting: {job}\nResume file: {resume}", max_turns=8, hooks=log)
except AgentsException as error:  # e.g. the model's JSON did not match JobMatch
    sys.exit(f"\nThe agent did not return a valid JobMatch ({type(error).__name__}): {error}\nRun it again, or try another model.")

# Our code checks the tool results: if a tool failed, the JobMatch can only be made up.
errors = [str(item.output) for item in result.new_items
          if item.type == "tool_call_output_item" and str(item.output).startswith("Error")]
if errors:
    sys.exit("\nA tool failed, so nothing was saved:\n- " + "\n- ".join(errors))

match: JobMatch = result.final_output  # a real Python object, not text
checked = check_and_save(match, resume_text(resume))

print(f"\nFinished in {log.elapsed():.1f}s\n")
print(f"{match.job_title} at {match.company}: match score {checked['score']}%")
print("Proven skills:", ", ".join(s.skill for s in checked["verified"]) or "none")
if checked["unverified"]:
    print("Check these, proof not found in resume:", ", ".join(s.skill for s in checked["unverified"]))
print("To learn:", ", ".join(s.skill for s in match.missing_skills) or "none")
print("\nSaved output/job-match.md, output/cover-letter.md and output/job-match.json")
