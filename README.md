# YouTube AutoPilot — Phase 1 Cloud Foundation

This Phase 1 package migrates the Phase 2 starter into a public GitHub repository and adds a safe cloud validation workflow. It does **not** yet render videos, call Claude's API, or upload to YouTube.

## Phase 1 cloud test

1. Push this repository to GitHub as a **public** repository.
2. Open **Actions** and enable workflows if GitHub asks.
3. Select **YouTube AutoPilot - Phase 1 Cloud Check**.
4. Select **Run workflow** → **Run workflow**.
5. Open the run and verify that both queue validation and unit tests pass.

The workflow runs on GitHub's hosted `ubuntu-latest` runner. Your laptop does not run the cloud job.

## Content queue

Edit `data/content_queue.json`. Example item:

```json
{
  "version": 1,
  "items": [
    {
      "id": "short-001",
      "topic": "A topic in my channel niche",
      "format": "short",
      "language": "English + Urdu",
      "status": "draft"
    }
  ]
}
```

Supported formats: `short`, `long`.
Supported languages: `English`, `Urdu`, `English + Urdu`.
Supported statuses: `draft`, `approved`, `processing`, `ready`, `published`, `failed`.

## Security

Never commit `.env`, OAuth tokens, API keys, `client_secrets.json`, `credentials.json`, or personal account data. `.gitignore` excludes common secret and local-output files. Keep YouTube credentials out of the repository and do not configure publishing secrets in Phase 1.

## Existing Phase 2 app

The original Flask dashboard and local Ollama content generator are retained as legacy starter code. The cloud workflow does not run the Flask app and does not require Ollama. We will replace local Ollama with a provider interface in a later phase; Claude Free web access is not a Claude API key.

## Current scope

- GitHub Actions manual cloud run and push-triggered validation
- JSON editorial queue
- Queue schema validation
- Unit tests
- Secret-safe ignore rules
- No automatic publishing or scheduled public uploads
