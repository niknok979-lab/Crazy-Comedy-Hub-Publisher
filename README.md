# Crazy Comedy Hub Publisher

A GitHub Actions project that creates original vertical comedy Shorts with generated English narration and on-screen captions.

## What is in this repository

- `publisher/generate_short.py`: creates an approximately 60-second, 9:16 MP4 from original comedy story templates, using Edge TTS, Pillow and FFmpeg.
- `publisher/upload_youtube.py`: uploads the generated MP4 using the YouTube Data API.
- `.github/workflows/daily-shorts.yml`: scheduled six times daily (Myanmar time schedule is approximate) and can also be started manually.

## Current status

- Repository write access: working.
- Video-generation code and scheduled workflow: added.
- YouTube Data API: enabled in Google Cloud.
- YouTube OAuth refresh token and upload secrets: not configured yet.
- Until OAuth secrets are configured, generated videos are saved as GitHub Actions artifacts for three days; they are not uploaded.

## Configure YouTube upload securely

In GitHub, open **Settings → Secrets and variables → Actions → New repository secret** and add:

1. `YOUTUBE_CLIENT_SECRET_JSON`: the complete OAuth client JSON downloaded from Google Cloud. The JSON must contain an `installed` or `web` client.
2. `YOUTUBE_REFRESH_TOKEN`: the OAuth refresh token for the YouTube channel that should receive uploads.

Never put credentials in source files, commits, chat messages, or screenshots. Do not share the client secret or refresh token.

Uploads default to **unlisted** while testing. Change the workflow only after a successful test and explicit approval to publish publicly.

## Important limits

GitHub-hosted runners, free text-to-speech services, and scheduled workflows have quotas and can occasionally fail or start late. Six runs per day are scheduled, not guaranteed. The current stories are a small starter set and will repeat; this is a working prototype, not an unlimited AI story/video service.
