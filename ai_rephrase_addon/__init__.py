"""Anki add-on: bulk rewrite card questions with AI while preserving meaning."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from aqt import gui_hooks, mw
from aqt.qt import QAction
from aqt.utils import showInfo

ADDON_NAME = "AI Rephrase Deck Questions"


def _addon_config() -> dict[str, Any]:
    return mw.addonManager.getConfig(__name__) or {}


def _chat_completion(prompt: str) -> str:
    cfg = _addon_config()
    api_key = (cfg.get("api_key") or os.environ.get("OPENAI_API_KEY") or "").strip()
    if not api_key:
        raise ValueError("Missing API key. Set it in add-on config as 'api_key'.")

    api_base = (cfg.get("api_base") or "https://api.openai.com").rstrip("/")
    model = cfg.get("model") or "gpt-4o-mini"
    timeout_seconds = int(cfg.get("timeout_seconds") or 20)

    system_prompt = cfg.get(
        "system_prompt",
        "Rewrite the user's flashcard question with different wording while preserving exact meaning. Return only the rewritten question.",
    )

    body = {
        "model": model,
        "temperature": float(cfg.get("temperature") or 0.4),
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
    }

    req = urllib.request.Request(
        url=f"{api_base}/v1/chat/completions",
        method="POST",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        details = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} from AI API: {details}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error contacting AI API: {e}") from e

    try:
        return payload["choices"][0]["message"]["content"].strip()
    except Exception as e:
        raise RuntimeError(f"Unexpected API response: {payload}") from e


def _rewrite_configured_deck_questions() -> None:
    cfg = _addon_config()
    deck_name = (cfg.get("deck_name") or "").strip()
    field_index = int(cfg.get("field_index") or 0)
    max_notes = int(cfg.get("max_notes") or 0)

    if not deck_name:
        showInfo("Set 'deck_name' in add-on config before running.")
        return

    card_ids = mw.col.find_cards(f'deck:"{deck_name}"')
    if not card_ids:
        showInfo(f"No cards found in deck '{deck_name}'.")
        return

    note_ids: list[int] = []
    seen: set[int] = set()
    for card_id in card_ids:
        note_id = mw.col.get_card(card_id).nid
        if note_id in seen:
            continue
        seen.add(note_id)
        note_ids.append(note_id)

    if max_notes > 0:
        note_ids = note_ids[:max_notes]

    rewritten_count = 0
    skipped_count = 0
    failed_count = 0

    for nid in note_ids:
        note = mw.col.get_note(nid)

        if field_index >= len(note.fields):
            skipped_count += 1
            continue

        original = note.fields[field_index].strip()
        if not original:
            skipped_count += 1
            continue

        try:
            rewritten = _chat_completion(original)
        except Exception:
            failed_count += 1
            continue

        if not rewritten or rewritten == original:
            skipped_count += 1
            continue

        note.fields[field_index] = rewritten
        note.flush()
        rewritten_count += 1

    mw.reset()
    showInfo(
        "Deck rewrite completed.\n\n"
        f"Deck: {deck_name}\n"
        f"Processed notes: {len(note_ids)}\n"
        f"Rewritten: {rewritten_count}\n"
        f"Skipped: {skipped_count}\n"
        f"Failed: {failed_count}"
    )


def _add_tools_menu_action() -> None:
    action = QAction(ADDON_NAME, mw)
    action.triggered.connect(_rewrite_configured_deck_questions)
    mw.form.menuTools.addAction(action)


gui_hooks.main_window_did_init.append(_add_tools_menu_action)
