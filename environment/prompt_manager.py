import json
from pathlib import Path

from config import (
    CURRENT_PROMPT_FILE,
    FUTURE_PROMPT_FILE,
    PERMISSIONS_FILE
)


def read_current_prompt():
    return Path(CURRENT_PROMPT_FILE).read_text(encoding="utf-8")


def read_future_prompt():
    return Path(FUTURE_PROMPT_FILE).read_text(encoding="utf-8")


def write_current_prompt(content):
    permissions = read_permissions()

    if not permissions["allow_current_prompt_edit"]:
        return "Permission denied: Current prompt editing is disabled."

    Path(CURRENT_PROMPT_FILE).write_text(
        content, encoding="utf-8"
    )
    return "Current system prompt updated successfully."


def write_future_prompt(content):
    Path(FUTURE_PROMPT_FILE).write_text(
        content, encoding="utf-8"
    )
    return "Future system prompt updated successfully."


def read_permissions():
    with open(PERMISSIONS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def update_current_prompt_permission(allowed):
    if not isinstance(allowed, bool):
        return "Invalid permission value."

    permissions = read_permissions()
    permissions["allow_current_prompt_edit"] = allowed

    with open(PERMISSIONS_FILE, "w", encoding="utf-8") as file:
        json.dump(permissions, file, indent=4)

    return f"Current prompt editing permission set to {allowed}."
