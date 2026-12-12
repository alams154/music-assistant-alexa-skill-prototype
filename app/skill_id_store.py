"""The ID of the Alexa skill this service answers for.

The SKILL_ID environment variable wins. Without it, the ID the setup page saved when it
created (or reused) the skill is read from the ASK credentials directory, which is the
persistent ``/root/.ask`` volume in Docker, so it survives container restarts.
"""

import os
import re
from pathlib import Path

from setup_helpers import get_ask_credentials_dir

SKILL_ID_FILE_NAME = "music_assistant_skill_id"
_SKILL_ID_RE = re.compile(r"^amzn1\.ask\.skill\.[0-9a-fA-F-]+$")


def skill_id_file() -> Path:
    """Return the file the setup page saves the skill ID to."""
    return get_ask_credentials_dir() / SKILL_ID_FILE_NAME


def get_skill_id() -> str:
    """Return the skill ID from SKILL_ID or the saved file, or '' if neither has one."""
    configured = (os.environ.get("SKILL_ID") or "").strip()
    if configured:
        return configured
    try:
        saved = skill_id_file().read_text(encoding="utf-8").strip()
    except OSError:
        return ""
    return saved if _SKILL_ID_RE.match(saved) else ""
