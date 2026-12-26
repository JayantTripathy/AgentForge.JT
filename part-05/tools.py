"""AgentForge.JT - Part 5: the two tools. They now also remember what they read (for the guardrails)."""
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from agents import RunContextWrapper, function_tool
from pypdf import PdfReader

from checks import JobRun
from guardrails import no_hidden_instructions

HERE = Path(__file__).parent.resolve()
MAX_CHARS = 8000  # keep tool results short, so small local models don't get lost


class _TextOnly(HTMLParser):
    """Collects the visible text of a web page, skipping scripts and styles."""

    def __init__(self):
        super().__init__()
        self.parts, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip and data.strip():
            self.parts.append(data.strip())


def _local_file(name: str) -> Path:
    """Only allow files inside this project folder."""
    path = (HERE / name).resolve()
    if not path.is_relative_to(HERE):
        raise ValueError("only files inside the project folder can be read")
    if not path.is_file():
        files = ", ".join(sorted(p.name for p in HERE.iterdir() if p.suffix in (".txt", ".pdf", ".md")))
        raise ValueError(f"file '{name}' not found. Files you can use: {files}")
    return path


def _pdf_text(source) -> str:
    """Text of a PDF, from a file path or from downloaded bytes."""
    reader = PdfReader(BytesIO(source) if isinstance(source, bytes) else source)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


@function_tool(tool_output_guardrails=[no_hidden_instructions])  # checked before the model sees it
def fetch_job_post(ctx: RunContextWrapper[JobRun], source: str) -> str:
    """Get the text of a job posting (a web page, a PDF, or a text file).

    Args:
        source: The exact file name or web address the user gave, such as sample_job.txt.
    """
    try:
        if source.startswith(("http://", "https://")):
            request = Request(source, headers={"User-Agent": "Mozilla/5.0 (AgentForge.JT tutorial)"})
            with urlopen(request, timeout=20) as response:
                data = response.read()
            if data.startswith(b"%PDF"):  # a PDF link, not a web page
                text = _pdf_text(data)
            else:
                parser = _TextOnly()
                parser.feed(data.decode("utf-8", errors="ignore"))
                text = "\n".join(parser.parts)
        else:
            path = _local_file(source)
            text = _pdf_text(path) if path.suffix.lower() == ".pdf" else path.read_text(encoding="utf-8")
    except (ValueError, OSError) as error:  # missing file, bad address, no internet
        return f"Error: could not read the job posting: {error}"
    if len(text.split()) < 30:  # images, a login page, or an empty page
        return "Error: no readable job text found. Save the job as a .txt file and use that."
    ctx.context.job_text = text[:MAX_CHARS]  # remembered for the output guardrail and the report
    return ctx.context.job_text


def resume_text(file_name: str) -> str:
    """Read a resume (PDF or text) from the project folder. Plain Python, so report.py can use it too."""
    path = _local_file(file_name)
    return _pdf_text(path) if path.suffix.lower() == ".pdf" else path.read_text(encoding="utf-8")


@function_tool
def read_resume(ctx: RunContextWrapper[JobRun], file_name: str) -> str:
    """Read the candidate's resume and return its text.

    Args:
        file_name: A PDF or text file in the project folder, such as sample_resume.pdf.
    """
    try:
        ctx.context.resume_text = resume_text(file_name)[:MAX_CHARS]
        return ctx.context.resume_text
    except ValueError as error:
        return f"Error: {error}"
