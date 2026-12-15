# Phase 1 deployment checklist

1. Create a new **Public** GitHub repository named `youtube-autopilot`.
2. Extract this ZIP on Windows.
3. Open the extracted folder in File Explorer.
4. Upload the *contents* of the folder to the repository root (not the outer folder itself).
5. Commit the files to `main`.
6. Open the repository's **Actions** tab. If prompted, enable workflows.
7. Choose **YouTube AutoPilot - Phase 1 Cloud Check** and click **Run workflow**.
8. Confirm the run is green and the two steps `Validate content queue` and `Run unit tests` pass.

If uploading through the browser, GitHub's web upload interface may not upload a whole directory tree conveniently. For the most reliable upload, use GitHub Desktop or Git in PowerShell as described in the chat instructions.
