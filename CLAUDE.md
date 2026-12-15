# Claude project rules

- Keep the project compatible with a 4 GB Windows laptop; do heavy processing on hosted runners.
- Do not require Ollama or local model downloads in cloud workflows.
- Do not assume Claude Free includes API access.
- Never add real credentials, OAuth tokens, or `.env` files to source control.
- Keep video upload disabled until the user explicitly configures and tests YouTube OAuth.
- Prefer small, testable changes and update tests with every behavior change.
- Do not claim a feature works until its workflow or tests demonstrate it.
