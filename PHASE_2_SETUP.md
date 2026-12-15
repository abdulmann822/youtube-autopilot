# Phase 2 — Local AI content generation

## What this phase adds
- User-defined channel niche and topic input
- English, Urdu, or bilingual English + Urdu output
- Short and long-form script formats
- Titles, descriptions, tags and scripts saved in SQLite
- Local AI generation through Ollama (no paid API key)
- Basic offline fallback if Ollama is not running

## Install Ollama on Windows
1. Download Ollama from https://ollama.com/download/windows
2. Install and open Ollama.
3. Open PowerShell and run:
   `ollama pull qwen2.5:3b`
4. Check the model is available:
   `ollama list`
5. Keep Ollama running while using AutoPilot.

The first generation may take longer while the model loads. Performance depends on your PC RAM/CPU/GPU. If your computer struggles, use a smaller model available in Ollama.

## Run AutoPilot
1. Extract the updated ZIP.
2. Double-click `run_windows.bat`.
3. Open http://127.0.0.1:5000
4. Select **Generate content**.
5. Enter your own channel niche and a video topic.
6. Choose Shorts or long-form, language and target duration.
7. Click **Generate script + metadata**.
8. Open **View generated script** in the dashboard.

## Important
The user's exact niche has not yet been provided, so the app asks for it on each content package. Once you tell us the niche, we can add it as a saved default setting.

This phase generates text only. It does not yet create finished MP4 videos, voice-over, thumbnails, or schedule/publish content. Those are subsequent phases.
