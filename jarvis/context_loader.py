"""Load markdown context files that COMPLEMENT the base system prompt.

Files such as ``SOULS.md`` (the agent's personality, values and voice) or
``MEMORY.md`` (long-lived facts the agent should keep in mind) live in the
``context/`` directory next to this module. Their contents are *appended* to
— never replace — the base :data:`SYSTEM_PROMPT`, so the agent always keeps
its core instructions while gaining the extra context.

Content is split into two tiers so ADK can cache the stable part:

* **Static** — the base prompt plus the files in :data:`STATIC_FILES`
  (personality, rarely changes). Wired into the agent's ``static_instruction``,
  which ADK sends literally at the start of the request and can cache. Changing
  these files requires a restart to take effect.
* **Dynamic** — the files in :data:`DYNAMIC_FILES` (e.g. memory). Wired in via
  the :func:`instruction_provider` callable, so they are re-read on every
  invocation (hot-reload) and ADK's ``{state}`` templating is bypassed.
"""

from pathlib import Path

from google.adk.agents.readonly_context import ReadonlyContext

from .instructions import SYSTEM_PROMPT

CONTEXT_DIR = Path(__file__).parent / "context"

# Stable content: appended to the base prompt and cached (no hot-reload).
STATIC_FILES = ["SOULS.md"]
# Volatile content: re-read on every invocation (hot-reload).
DYNAMIC_FILES = ["MEMORY.md"]


def _title_from_filename(name: str) -> str:
    """Turn a filename like ``MEMORY.md`` into a heading like ``Memory``."""
    stem = name[:-3] if name.lower().endswith(".md") else name
    return stem.replace("_", " ").replace("-", " ").title()


def _load_files(names: list[str]) -> list[tuple[str, str]]:
    """Return ``(filename, content)`` for each non-empty file in ``names``.

    Names are read in the given order; missing or empty files are skipped.
    """
    sections: list[tuple[str, str]] = []
    for name in names:
        path = CONTEXT_DIR / name
        if not path.is_file():
            continue
        content = path.read_text(encoding="utf-8").strip()
        if content:
            sections.append((name, content))
    return sections


def _render(base: str, names: list[str]) -> str:
    """Render ``base`` followed by each named file under its own heading."""
    parts = [base.strip()] if base.strip() else []
    for name, content in _load_files(names):
        parts.append(f"# {_title_from_filename(name)}\n\n{content}")
    return "\n\n".join(parts)


def build_static_instruction(base_prompt: str = SYSTEM_PROMPT) -> str:
    """Build the cacheable instruction: base prompt + :data:`STATIC_FILES`.

    Read once at import time and passed to the agent's ``static_instruction``.
    """
    return _render(base_prompt, STATIC_FILES)


def build_dynamic_instruction() -> str:
    """Build the hot-reloaded instruction from :data:`DYNAMIC_FILES`."""
    return _render("", DYNAMIC_FILES)


def instruction_provider(context: ReadonlyContext) -> str:
    """ADK ``InstructionProvider``: rebuild the dynamic instruction each call."""
    return build_dynamic_instruction()
