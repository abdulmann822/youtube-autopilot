# YouTube API setup (one-time)

1. Open Google Cloud Console: https://console.cloud.google.com/
2. Create a project and enable **YouTube Data API v3**.
3. Configure the OAuth consent screen for your use.
4. Create credentials: **OAuth client ID** → **Desktop app**.
5. Download the JSON file and place it in this project folder as `client_secrets.json`.
6. Start the app and use Upload privately on a content item that has an MP4 file.
7. On the first upload, a browser window opens. Sign in to the Google account that owns the YouTube channel and grant upload permission.

The app stores `token.json` locally so you normally do not need to authorize every time. Never share `client_secrets.json` or `token.json`.

Google's official guide: https://developers.google.com/youtube/data/guides/uploading_a_video

Note: uploads from some unverified API projects may be restricted to private viewing until the project completes Google's required audit/compliance process. Check the current Google Cloud / YouTube API status for your project.
