"""AgentForge.JT - helpers for running the agent free on a local Ollama model.

You don't need to read this file to follow Part 4. It holds the small fixes that make
little local models (such as llama3.2:3b) behave well on a normal laptop.
"""
import os

from openai import AsyncOpenAI
from agents import ModelSettings, OpenAIChatCompletionsModel, set_tracing_disabled


def _tools_used(items) -> set[str]:
    return {item.get("name") for item in items if isinstance(item, dict) and item.get("type") == "function_call"}


def _nudge(items, text):
    """Add a short user message at the end. Ollama shows small models their tools
    reliably only when the last message is from the user."""
    items = [{"role": "user", "content": items}] if isinstance(items, str) else list(items)
    if items[-1].get("role") != "user":
        items.append({"role": "user", "content": text})
    return items


class LocalModel(OpenAIChatCompletionsModel):
    """Two fixes for small local models:
    1. On Ollama a reply can call tools OR follow a JSON schema, not both. So we ask for
       the tools first (no schema) and for the JSON last (no tools).
    2. They often call every tool at once. We keep only the first call."""

    async def get_response(self, system_instructions, input, model_settings, tools, output_schema, handoffs, *args, **kwargs):
        wants_json = output_schema is not None and not output_schema.is_plain_text()
        if tools and wants_json:
            pending = {tool.name for tool in tools} - _tools_used(input if isinstance(input, list) else [])
            if pending:  # step 1: still tools to call, so no schema yet
                items = _nudge(input, f"Continue with the next step: call {sorted(pending)[0]}.")
                for _ in range(3):  # small models sometimes answer in text instead of calling a tool
                    response = await super().get_response(system_instructions, items, model_settings,
                                                          tools, None, handoffs, *args, **kwargs)
                    calls = [item for item in response.output if item.type == "function_call"]
                    if calls:
                        response.output = [calls[0]]
                        return response
                    items = items + [{"role": "user", "content": "Please call the tool now."}]
            # step 2: everything is read, so ask for the JSON, with no tools
            items = _nudge(input, "Now give the final answer as JSON.")
            return await super().get_response(system_instructions, items, model_settings,
                                              [], output_schema, handoffs, *args, **kwargs)
        return await super().get_response(system_instructions, input, model_settings,
                                          tools, output_schema, handoffs, *args, **kwargs)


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
        max_tokens=int(os.getenv("OLLAMA_MAX_TOKENS", "2000")),  # room for the JSON + cover letter
        temperature=0.2,  # less random, so small models follow the steps better
        # Qwen3 "thinks" before answering, which is very slow on a CPU: switch it off.
        extra_body={"reasoning_effort": "none"} if "qwen3" in name else None,
    )
    return LocalModel(model=name, openai_client=client), settings, name
