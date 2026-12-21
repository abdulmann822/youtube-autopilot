# Phase 7 - ALNOOR Ultra Premium 40s Video

## What this package adds
- A 40-second maximum vertical 1080x1920 video.
- Very subtle, controlled camera push-in (no shake).
- Five different transitions between six scenes.
- Urdu or English synthetic voice-over.
- YouTube SEO metadata in `SEO_METADATA_PHASE7.json`.
- Scene 4 uses a headless mannequin: no face, eyes, nose or mouth.

## Important
This workflow reuses the Phase 6 scene images for scenes 1, 2, 3, 5 and 6.
It replaces Scene 4 with the new faceless/headless mannequin image included here.
The generated images are promotional mockups; use real product photos if exact fabric colour,
weave or stock accuracy is important.

## Install into your existing repository
Copy these package files/folders into:
`C:\Users\dell\Desktop\YouTube_AutoPilot_Phase1`

Do not delete Phase 1 through Phase 6. Keep the existing `assets/phase6` folder.

Then run in PowerShell:
```powershell
git add .github/workflows/phase7-alnoor-premium.yml scripts/render_phase7.py assets/phase7/scene-04-faceless-mannequin.jpg SEO_METADATA_PHASE7.json PHASE_7_SETUP.md
git commit -m "Add Phase 7 ALNOOR ultra premium 40 second video"
git push origin main
```

## Run the workflow
GitHub repository > Actions > `Phase 7 - ALNOOR Ultra Premium 40s Video` > Run workflow.
Choose `ur` for Pakistani Urdu male synthetic voice or `en` for English.
Download the artifact after the workflow succeeds.

## Note
The voice is generated using Microsoft Edge TTS and is synthetic, not a recorded human presenter.
