---
title: CAISO Load Forecast
emoji: ⚡
colorFrom: blue
colorTo: yellow
sdk: gradio
sdk_version: 4.44.0
app_file: app.py
pinned: false
license: mit
---

# CAISO Load Forecast (HF Space)

This directory is published as a Hugging Face Space. The frontmatter above is the Space metadata
required by HF — do not remove it.

## Local development

```bash
just dashboard        # runs app.py on http://localhost:7860
```

## Deployment

```bash
just publish-space
```

The publish script reads `HF_TOKEN` from the environment and pushes this directory to
`huggingface.co/spaces/<you>/caiso-forecast`.

## What's in the Space

- `app.py` — Gradio entrypoint
- `requirements.txt` — Python deps installed by HF (kept minimal vs the dev environment)

The Space loads the registered model from HF Hub (or a checked-in artifact) and renders:

1. A forecast chart for the next 24 hours (p10/p50/p90)
2. A live MAPE comparison against CAISO's published forecast over the last 7 days
3. A drift indicator
