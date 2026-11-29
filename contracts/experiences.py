"""The six experiences, from one source: instructions/*.md.

get_instructions returns instructions(name). The same text is also served as
MCP prompts (PROMPTS / prompt_messages), in case a later Claude Desktop shows
them. Standard library only.
"""

from pathlib import Path

from tools import EXPERIENCES

FOLDER = Path(__file__).resolve().with_name("instructions")


def instructions(experience, definitions=""):
    """One experience's template, the shared rules, then the definitions (the layer's and mine, from the service)."""
    if experience not in EXPERIENCES:
        raise ValueError(f"unknown experience: {experience}")
    common = (FOLDER / "common.md").read_text(encoding="utf-8")
    template = (FOLDER / f"{experience}.md").read_text(encoding="utf-8")
    text = f"{template.rstrip()}\n\n---\n\n{common.rstrip()}\n"
    return text + (f"\n---\n\n{definitions.rstrip()}\n" if definitions else "")


def title(experience):
    return (FOLDER / f"{experience}.md").read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()


PROMPTS = [{"name": e, "title": title(e), "description": f"{title(e)} from my work layer.", "arguments": []}
           for e in EXPERIENCES]


def prompt_messages(experience, definitions=""):
    return [{"role": "user", "content": {"type": "text", "text": instructions(experience, definitions)}}]
