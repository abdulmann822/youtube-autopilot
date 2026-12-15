# Phase 2 — Cloud product-video rendering

This phase adds a manually triggered cloud workflow that creates a 20-second vertical product-promotion video from a real product photo, product details and a voiceover.

## Important limits

- Rendering happens on GitHub's hosted Ubuntu runner, not on your 4 GB laptop.
- The workflow is manual. It does not publish to YouTube or send WhatsApp messages.
- The Urdu/English narration uses `edge-tts`, a third-party community package that accesses Microsoft's online speech service. It needs internet access and may be rate-limited or changed by the provider. It is not a contractual unlimited-free service.
- GitHub Actions artifact retention is temporary (7 days in this workflow). Download the MP4 after a successful run.
- This stage uses one photo per product and a simple animated-video pipeline foundation; more scenes, subtitles, multiple images and YouTube upload will be later phases.
- Do not commit private customer data, tokens, passwords or API keys.

## Setup

1. Copy `data/products.example.json` to `data/products.json`.
2. Edit the product name, colour, confirmed fabric details, optional price and WhatsApp number.
3. Put your own product photo at `assets/products/suit-001.jpg` (or change the `image` path in the JSON).
4. Commit and push the new Phase 2 files to the `main` branch.
5. On GitHub, open **Actions** → **YouTube AutoPilot - Phase 2 Product Video** → **Run workflow**.
6. Choose product ID `suit-001` and language `ur` or `en`.
7. Download the MP4 from the run's **Artifacts** section.

## WhatsApp number format

Use international digits only, including country code, without `+`, spaces or dashes. Example format for Pakistan: `923XXXXXXXXX`. Replace the example with your actual business number.

## Local validation

This project is designed to render in GitHub Actions. Your laptop only needs Git and a browser for this stage; do not install FFmpeg or run the render locally.
