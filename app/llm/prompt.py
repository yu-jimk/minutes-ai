from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable, Mapping

import yaml


def _load_presets() -> dict[str, str]:
    """Load prompt presets from presets.yaml"""
    preset_file = Path(__file__).parent / "presets.yaml"
    if not preset_file.exists():
        raise FileNotFoundError(f"Preset file not found: {preset_file}")
    with open(preset_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    # Extract system_prompt from each preset
    presets: dict[str, str] = {}
    for key, config in data.items():
        if isinstance(config, dict) and "system_prompt" in config:
            presets[key] = config["system_prompt"].strip()
    return presets


# Load presets at module import time
PROMPT_PRESETS = _load_presets()


def build_prompt(
    transcript_items: Iterable[Mapping[str, str]],
    preset: str = "minutes",
    custom_template: str | None = None,
) -> str:
    """
    Build a summarization prompt.

    - preset: key in PROMPT_PRESETS (e.g., "minutes", "lecture").
    - custom_template: if provided, overrides preset entirely.
    """

    template = custom_template or PROMPT_PRESETS.get(preset) or PROMPT_PRESETS["minutes"]
    lines: list[str] = [template, "\n=== 発言ログ（時系列のまま、整形せず） ===\n"]
    for item in transcript_items:
        ts = item.get("timestamp", "")
        text = item.get("text", "")
        lines.append(f"[{ts}] {text}")
    lines.append("\n=== 以上。上記のみから要約してください。===")
    return "\n".join(lines)


# Backward compatible alias for minutes
def build_minutes_prompt(transcript_items: Iterable[Mapping[str, str]]) -> str:  # pragma: no cover - thin wrapper
    return build_prompt(transcript_items, preset="minutes")


def get_preset_info(preset: str) -> dict | None:
    """Get full preset config (name, description, prompt) from presets.yaml"""
    preset_file = Path(__file__).parent / "presets.yaml"
    if not preset_file.exists():
        return None
    with open(preset_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data.get(preset)

