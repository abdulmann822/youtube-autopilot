# Phase 8 — ALNOOR Smart Fashion Marketing Engine

Built only for men's Shalwar Kameez and unstitched fabric promotion.

## Features
- 12 niche-specific creative formats with a 5-style no-repeat window.
- New opening hook and SEO title, description and tags on each run.
- Two thumbnail options for manual A/B comparison.
- Optional video quality checks: <=40 seconds, 1080x1920, audio present, non-empty file.
- Platform-named copies for YouTube Shorts, Instagram Reels, Facebook Reels and TikTok.
- Analytics CSV template for recording views, CTR, retention and WhatsApp enquiries.

## Important limitations
- The style library is a rotation of creative formats, not a live trend feed.
- Metadata is template-generated; review claims and product details before publishing.
- A/B testing is manual. Compare performance in platform analytics; this does not auto-change published thumbnails.
- Analytics CSV is a tracking template. Automatic YouTube analytics requires API/OAuth setup.
- Platform exports are copies of the same vertical master; this workflow does not publish videos.
- This phase generates marketing assets and optional QA around your Phase 7 video; it does not render a new video.

## Install
Copy these files/folders into `C:\Users\dell\Desktop\YouTube_AutoPilot_Phase1`, merging folders. Keep Phase 1–7 safe.

```powershell
git add .github/workflows/phase8-smart-marketing.yml scripts/phase8_engine.py scripts/generate_thumbnails.py data/product_config.json data/trend_history.json data/analytics_template.csv PHASE_8_SETUP.md
git commit -m "Add Phase 8 ALNOOR smart fashion marketing engine"
git push origin main
```

Run GitHub > Actions > Phase 8 - ALNOOR Smart Fashion Marketing Engine > Run workflow.
Download the artifact after success.

Update `data/product_config.json` for each product. Price 2500 has no currency symbol because currency was not confirmed.
