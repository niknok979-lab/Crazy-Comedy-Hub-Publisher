# Crazy Comedy Hub Publisher

Automation project for creating original vertical comedy Shorts and publishing them to YouTube.

## Current setup status

- Repository connection: working.
- YouTube Data API: enabled in the Google Cloud project.
- YouTube OAuth credentials and upload authorization: not configured yet.
- Automated video generation and scheduled uploads: not configured yet.

## Safety and publishing

Uploads should remain private or unlisted during testing. Never commit OAuth client secrets, refresh tokens, API keys, or other credentials to this repository. Store credentials in GitHub Actions secrets.

## Next steps

1. Add the video-generation workflow and scripts.
2. Configure YouTube OAuth securely.
3. Run a manual test before enabling a publishing schedule.
