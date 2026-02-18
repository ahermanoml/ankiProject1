# Anki AI Deck Question Rephraser

This add-on rewrites the **question field** for every note in a predetermined deck
using an OpenAI-compatible chat API.

## Why this helps

If you memorize exact wording, your recall can become pattern-matching instead of
concept understanding. Rephrasing questions across an entire deck helps reduce that.

## What it does

- Adds a Tools menu action: **AI Rephrase Deck Questions**.
- Reads the configured deck name from `config.json`.
- Rewrites one configured field (`field_index`) for each unique note in that deck.
- Shows a summary (`rewritten`, `skipped`, `failed`) when finished.

## Install locally

1. In Anki, go to **Tools → Add-ons → View Files**.
2. Create a folder, for example `ai_rephrase_addon`.
3. Copy these files into that folder:
   - `__init__.py`
   - `config.json`
4. Restart Anki.

## Configure

In Anki:

1. **Tools → Add-ons**
2. Select this add-on
3. **Config**

Minimum required values:

```json
{
  "api_key": "YOUR_KEY",
  "deck_name": "My Deck"
}
```

Useful options:

- `field_index`: which note field to rewrite (default `0` for first field)
- `max_notes`: limit how many notes to process (`0` = all)
- `model`, `temperature`, `system_prompt`, `timeout_seconds`, `api_base`

## Usage

1. Set `deck_name` in config to the exact Anki deck name.
2. In Anki, click **Tools → AI Rephrase Deck Questions**.
3. Wait for completion and review the summary dialog.

## Important notes

- This changes note content in bulk; back up/sync first.
- One note can have multiple cards; add-on rewrites each note once.
- AI output can drift meaning, so start with a small `max_notes` trial.
