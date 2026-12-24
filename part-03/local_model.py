"""AgentForge.JT - helpers for running the agent free on a local Ollama model.

You don't need to read this file to follow Part 3. It holds the small fixes that make
little local models (such as llama3.2:3b) behave well on a normal laptop.
"""
import os

from openai import AsyncOpenAI
from agents import ModelSettings, OpenAIChatCompletionsModel, RunConfig, set_tracing_disabled


class OneToolAtATime(OpenAIChatCompletionsModel):
    """Small local models often call every tool at once, so they save the report before
    reading anything. Keep only the first call; the model makes the next one next turn."""

    async def get_response(self, *args, **kwargs):
        response = await super().get_response(*args, **kwargs)
        calls = [item for item in response.output if item.type == "function_call"]
        response.output = [item for item in response.output if item not in calls[1:]]
        return response


def ollama_model():
    """Returns (model, model_settings, model_name) for the local Ollama model in .env."""
    set_tracing_disabled(True)  # the trace viewer is part of the OpenAI dashboard
    name = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    # On a CPU each step can take minutes: wait long (default 30 min) and never retry,
    # because a retry would start the slow step all over again.
    client = AsyncOpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        timeout=float(os.getenv("OLLAMA_TIMEOUT", "1800")),
        max_retries=0,
    )
    settings = ModelSettings(
        max_tokens=int(os.getenv("OLLAMA_MAX_TOKENS", "1500")),  # stops endless writing
        temperature=0.2,  # less random, so small models follow the steps better
        # Qwen3 "thinks" before answering, which is very slow on a CPU: switch it off.
        extra_body={"reasoning_effort": "none"} if "qwen3" in name else None,
    )
    return OneToolAtATime(model=name, openai_client=client), settings, name


def ollama_run_config(report_saved):
    """Ollama shows llama3.2 its tools only when the last message is from the user, so after
    a tool result the model forgets them. Until the report is saved, add a short user message.
    report_saved is a function that returns True once save_file has worked."""

    def keep_tools_visible(data):
        last = data.model_data.input[-1]
        if not report_saved() and last.get("role") != "user":
            data.model_data.input.append({"role": "user", "content": "Continue with the next step."})
        return data.model_data

    return RunConfig(call_model_input_filter=keep_tools_visible)
