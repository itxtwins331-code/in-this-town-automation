# In This Town — free scheduled Roblox-inspired story Shorts starter

This starter creates one original fictional, Roblox-inspired town roleplay story Short each day using Gemini API text generation, Edge TTS narration, original procedural block-town scene cards made with Pillow, FFmpeg rendering, and YouTube Data API upload. The channel brand is **In This Town**. It is an unofficial fan-made storytelling concept, not affiliated with or endorsed by Roblox.

## Important limits
- No paid service is intentionally used. Gemini free-tier quotas and availability can change; if your account/model has no free quota, the workflow stops rather than billing you.
- Edge TTS is an unofficial community client using Microsoft's online speech service; it can be rate-limited or stop working. It has no uptime guarantee.
- GitHub Actions is free for standard runners in public repositories. Keep this repository public if you want to rely on the public-repository free runner allowance. Never commit API keys, OAuth files, or tokens.
- The visual style is original procedural block-town scene cards with text overlays, not cinematic generated footage or actual Roblox gameplay. Review for quality and YouTube monetization suitability.
- Upload privacy defaults to UNLISTED for safety. Change `UPLOAD_PRIVACY` to `public` only after you have tested several uploads and accept automatic publishing.
- Scheduled GitHub Actions can be delayed or skipped during platform load; this is not a guaranteed hosting SLA.

## 1. Create a public GitHub repository
Create an empty public repository named `in-this-town-automation`. Upload all files in this folder, including `.github/workflows/daily.yml`.

## 2. Get a Gemini API key
Open https://aistudio.google.com/app/apikey, create a key, and add it to the repository as an Actions secret named `GEMINI_API_KEY`.

GitHub: repository → Settings → Secrets and variables → Actions → New repository secret.

## 3. Enable YouTube uploads
In https://console.cloud.google.com/:
1. Create a Google Cloud project.
2. Enable **YouTube Data API v3**.
3. Configure OAuth consent screen / Google Auth Platform. Add your own Google account as a test user while testing.
4. Create OAuth Client ID → Desktop app; download its JSON and save it locally as `client_secret.json` beside `auth_youtube.py`.
5. On your own computer, install Python 3.11+ and run:
   `pip install google-auth-oauthlib`
   `python auth_youtube.py`
6. Complete Google's consent screen. This creates `token.json`.
7. Copy the entire contents of `token.json` into a GitHub Actions secret named `YOUTUBE_TOKEN_JSON`.
8. Do not upload `client_secret.json` or `token.json` into the repository.

For unattended operation, do not leave the OAuth app in **Testing**: Google says external apps in Testing issue refresh tokens that expire after 7 days for scopes beyond basic profile. Set the app to **In production** and reauthorize. You may see an unverified-app warning; only authorize your own app if you understand and trust the code. Verification may be needed for broader distribution.

## 4. Test before public publishing
In GitHub → Actions → `Create and upload one In This Town story Short` → Run workflow. It uploads as **unlisted**. Check the video, narration, title and channel. The workflow is scheduled daily at 19:00 Pakistan time (14:00 UTC).

After you are satisfied, edit `.github/workflows/daily.yml` and change `UPLOAD_PRIVACY: unlisted` to `UPLOAD_PRIVACY: public`, then commit the change.

## 5. Safety and reliability
- Monitor GitHub Actions runs and Gemini usage; free limits can be exhausted.
- Never expose secrets in logs or code.
- The workflow intentionally creates original fictional town-roleplay stories and original procedural block-town visuals; it does not scrape or reupload other creators' videos.
- Automated output can still be inaccurate, low-quality, or unsuitable. Check it periodically. No views or monetization are guaranteed.


## Topic and brand notes
- Channel branding: **In This Town**.
- Stories are original fictional town-roleplay stories inspired by social sandbox games.
- Do not use the Roblox logo, official assets, copied avatars, or imply Roblox endorsement. Use your own original characters and graphics. Review Roblox's current brand guidance: https://en.help.roblox.com/hc/en-gb/articles/115001708126-Roblox-Name-and-Logo-Guidelines
- The story generator uses Roblox-related keywords for audience discovery, but the channel should be clearly described as unofficial fan-made content.
