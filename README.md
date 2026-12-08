# In This Town — Cloud Factory v2

**Target:** 5 original Roblox-inspired story Shorts per week, produced in GitHub-hosted cloud runners. Your 4 GB DDR3/i3 PC is not used for daily rendering.

## What v2 improves

- **Trend inputs:** reads YouTube's official `mostPopular` Gaming chart for India when `YOUTUBE_API_KEY` is configured, and Google Trends' public daily-trending RSS feed. It uses titles/topics only as trend signals; it does not copy scripts, footage, or another creator's story.
- **Original stories:** combines trend themes with randomized story structures, characters, town rules, escalating events, and endings. This is procedural story generation, not a hosted LLM. No AI API key or paid model is required.
- **Animated 3D:** Blender creates blocky Roblox-inspired characters and environments, with simple character motion, camera movement, and six changing shots. This is generated animation, not captured Roblox gameplay and not a clone of the reference creators' exact assets.
- **Voice/captions:** Edge TTS narration with synchronized SRT subtitles.
- **Editing:** FFmpeg vertical 9:16 H.264/AAC output with captions and optional licensed music.
- **Publishing:** YouTube upload through the official YouTube Data API. Optional Instagram Reels publishing through Meta's official Graph API, using Cloudflare R2 as public video hosting.

## Important truth about "fully free"

The workflow uses free tiers, but there is no guarantee of unlimited free cloud rendering, TTS, or API access. GitHub Actions is free for public repositories on standard hosted runners; private repository minutes are plan-limited. Cloudflare R2's standard tier currently includes 10 GB-month storage, 1M Class A operations, 10M Class B operations, and free egress; overages can cost money. Check provider limits before enabling billing.

Instagram API publishing requires an eligible Instagram Professional (Creator or Business) account, linked Facebook Page, Meta app permissions, and an accessible public video URL. Personal accounts cannot publish through this API. Tokens can expire or be revoked. Do not try to bypass account age or platform eligibility requirements.

## Not included / cannot be promised

- It cannot inspect every Instagram Reel or guarantee a trend is viral on both platforms. Instagram does not expose a public API for general trending-Reel discovery.
- YouTube's `mostPopular` chart is a trend signal, not a dedicated Shorts trend feed.
- It does not generate genuine Roblox Studio gameplay recordings. It creates original blocky 3D scenes in Blender.
- It does not guarantee five successful posts every week: free quotas, provider outages, expired tokens, failed renders, and API restrictions can interrupt runs.
- It does not guarantee views, virality, or monetization.

## Setup (one-time, browser-only on your PC)

### 1. GitHub repository

1. Sign in to GitHub and create `in-this-town-factory`.
2. Upload the contents of this folder to the repository root.
3. For the simplest no-cost runner setup, use a **public repository**. Never put private keys, passwords, OAuth files, or personal data in the repository.
4. In Settings → Actions → General, allow GitHub Actions.

The workflow runs Monday to Friday at 13:00 UTC (18:30 India time). GitHub may delay scheduled runs during busy periods; scheduled workflows are not guaranteed exact-time execution.

### 2. YouTube authorization

1. In Google Cloud Console, create a project and enable YouTube Data API v3.
2. Create OAuth credentials for a Desktop application and authorize the scope `https://www.googleapis.com/auth/youtube.upload`.
3. Obtain a refresh token using Google's OAuth flow for your own channel.
4. Add these as GitHub repository **Actions secrets**:
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`
5. Add repository variable `YOUTUBE_PRIVACY_STATUS` = `private` for the first test. Change it to `public` only after checking the private test.

YouTube's current documentation says unverified API projects are not forced to private uploads; public uploads are technically supported. Start private anyway to inspect quality. `videos.insert` is the official upload method. Sources: https://developers.google.com/youtube/data/reference/rest/v3/videos/insert and https://developers.google.com/youtube/data/guides/quota_and_compliance_audits

### 3. Trend data (recommended)

Add repository secret:
- `YOUTUBE_API_KEY`

Without it, the workflow still reads Google Trends RSS and uses a local topic fallback. YouTube `mostPopular` is retrieved for India / Gaming. The API does not return a full Instagram trend feed.

### 4. Optional Instagram Reels publishing

Only configure this if the account is eligible and the Meta app has the required permissions.

Requirements:
- Instagram Professional account (Creator or Business), linked to a Facebook Page.
- Meta app with Instagram content publishing permission.
- Instagram professional account ID and a valid Page/Instagram access token.
- Cloudflare R2 bucket with public access enabled through a public custom domain or public development URL. The public video URL must be fetchable by Meta.

Add these GitHub repository secrets:
- `IG_USER_ID`
- `IG_ACCESS_TOKEN`
- `IG_GRAPH_VERSION` (for example `v25.0`, but verify the currently supported version in Meta docs)
- `R2_ACCOUNT_ID`
- `R2_ACCESS_KEY_ID`
- `R2_SECRET_ACCESS_KEY`
- `R2_BUCKET`
- `R2_PUBLIC_BASE_URL` (e.g. your public bucket domain, no trailing slash)

The script uploads the MP4 to R2, creates a Reel media container, polls until processing is finished, then calls `media_publish`. If any Instagram secret is missing, Instagram publishing is skipped and YouTube can still proceed.

Official API overview: https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/
Reels publishing flow reference: https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api

### 5. First test

1. Add YouTube secrets and leave `YOUTUBE_PRIVACY_STATUS=private`.
2. Go to Actions → `In This Town Factory` → Run workflow.
3. Wait for the run. Download the `short-output` artifact and inspect it.
4. If the private upload and render look correct, change the repository variable to `public`.
5. Configure Instagram separately and test only after the YouTube workflow is stable.

## Customization

Edit `scripts/story_factory.py`:
- `RULES`, `CHARACTERS`, `CONSEQUENCES`, `TWISTS` define the fictional world-building ingredients.
- The trend terms are used as broad inspiration only.
- Avoid copying any source creator's script, audio, watermark, or footage.

Edit `scripts/create_scenes.py` to change colors, props, town layouts, camera moves, and animation.

## Safety and copyright

Use original scripts, generated assets, and music you have permission to use. Do not download and repost other creators' Reels or YouTube videos. If using background music, add a properly licensed file at `assets/music.mp3`; the workflow otherwise renders without music.
