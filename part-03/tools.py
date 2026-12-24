"""AgentForge.JT - Part 3: the three tools our agent can call."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

from agents import function_tool
from pypdf import PdfReader

HERE = Path(__file__).parent.resolve()
OUTPUT_DIR = HERE / "output"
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


@function_tool
def fetch_job_post(source: str) -> str:
    """Get the text of a job posting.

    Args:
        source: The exact file name or web address the user gave, such as sample_job.txt.
    """
    if source.startswith(("http://", "https://")):
        request = Request(source, headers={"User-Agent": "Mozilla/5.0 (AgentForge.JT tutorial)"})
        with urlopen(request, timeout=20) as response:
            html = response.read().decode("utf-8", errors="ignore")
        parser = _TextOnly()
        parser.feed(html)
        text = "\n".join(parser.parts)
    else:
        try:
            text = _local_file(source).read_text(encoding="utf-8")
        except ValueError as error:
            return f"Error: {error}"
    return text[:MAX_CHARS]


@function_tool
def read_resume(file_name: str) -> str:
    """Read the candidate's resume and return its text.

    Args:
        file_name: A PDF or text file in the project folder, such as sample_resume.pdf.
    """
    try:
        path = _local_file(file_name)
    except ValueError as error:
        return f"Error: {error}"
    if path.suffix.lower() == ".pdf":
        text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    else:
        text = path.read_text(encoding="utf-8")
    return text[:MAX_CHARS]


@function_tool
def save_file(file_name: str, content: str) -> str:
    """Save Markdown text to a file in the output folder.

    Args:
        file_name: A short file name such as job-match.md.
        content: The full Markdown text to save.
    """
    # Small models sometimes save only the headings. Tell them, so they can try again.
    if not any(line.strip() and not line.lstrip().startswith("#") for line in content.splitlines()):
        return "Error: the report has no text under its headings. Read the job and resume first, then save the full report."
    name = Path(file_name).name or "job-match.md"  # drops any folder part
    if not name.endswith(".md"):
        name += ".md"
    OUTPUT_DIR.mkdir(exist_ok=True)
    (OUTPUT_DIR / name).write_text(content, encoding="utf-8")
    return f"Saved to output/{name}"
