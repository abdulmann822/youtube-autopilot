# ALNOOR Phase 6 – Professional Winter Collection Video

## What is included
- Six separate generated promotional scene images in `assets/phase6/`
- `scripts/render_phase6.py` video renderer
- `.github/workflows/phase6-alnoor-video.yml` GitHub Actions workflow
- Vertical 1080x1920, 30 FPS output, approximately 48.5 seconds
- Urdu male synthetic voice (`ur-PK-AsadNeural`) or English voice (`en-US-GuyNeural`)
- Distinct pan directions and crossfade transitions
- No added background music

## Important visual and product notes
These scene images are AI-generated promotional mockups, not photographs of confirmed inventory. Scene 4 is a styling preview of a model wearing a navy shalwar kameez. The generated images may contain baked-in text or details. Replace them with actual product photographs before publishing if exact colour, weave, stitching, or stock accuracy is important.

The price is shown as `2500` because the currency was not confirmed. Confirm the price and product details before publishing. The Urdu voice is synthetic, not a real human recording.

## Add to the existing repository
Copy the contents of this ZIP into:
`C:\Users\dell\Desktop\YouTube_AutoPilot_Phase1`

Do not delete or replace Phase 1–5 files.

Then run in PowerShell from the project folder:
```powershell
git add .github/workflows/phase6-alnoor-video.yml scripts/render_phase6.py assets/phase6 PHASE_6_SETUP.md
git commit -m "Add Phase 6 ALNOOR professional video"
git push origin main
```

## Run the cloud render
1. Open the GitHub repository.
2. Select **Actions**.
3. Choose **Phase 6 - ALNOOR Professional Video**.
4. Select **Run workflow**.
5. Choose `ur` for Urdu or `en` for English.
6. Run the workflow and wait for the green check.
7. Open the completed run and download the artifact named `ALNOOR-Phase6-ur` or `ALNOOR-Phase6-en`.

The workflow has been prepared but has not been run in your GitHub account. The MP4 is only confirmed after the GitHub Actions run succeeds.
