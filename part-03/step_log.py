"""AgentForge.JT - prints a short, timed line for every step, so you can see where the agent is."""
import time

from agents import RunHooks


class StepLog(RunHooks):
    def __init__(self, model_name):
        self.model_name = model_name
        self.start = time.perf_counter()
        self.turn = 0
        self.t = {}
        self.saved = False  # becomes True when save_file really saved a report

    def _now(self):
        return f"[{time.perf_counter() - self.start:6.1f}s]"

    def elapsed(self):
        return time.perf_counter() - self.start

    async def on_llm_start(self, context, agent, system_prompt, input_items):
        self.turn += 1
        self.t["llm"] = time.perf_counter()
        print(f"{self._now()} turn {self.turn}: asking the model ({self.model_name})...", flush=True)

    async def on_llm_end(self, context, agent, response):
        took = time.perf_counter() - self.t.get("llm", time.perf_counter())
        u = response.usage
        print(f"{self._now()} turn {self.turn}: model replied in {took:.1f}s "
              f"({u.input_tokens} tokens in, {u.output_tokens} out)", flush=True)

    async def on_tool_start(self, context, agent, tool):
        self.t[tool.name] = time.perf_counter()
        print(f"{self._now()}   -> running tool {tool.name}", flush=True)

    async def on_tool_end(self, context, agent, tool, result):
        took = time.perf_counter() - self.t.get(tool.name, time.perf_counter())
        if tool.name == "save_file" and str(result).startswith("Saved"):
            self.saved = True
        preview = str(result).replace("\n", " ")[:70]
        print(f"{self._now()}   <- {tool.name} done in {took:.1f}s: {preview}", flush=True)
