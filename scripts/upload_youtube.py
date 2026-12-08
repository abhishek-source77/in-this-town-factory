import os, json
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"output"
story=json.loads((OUT/"story.json").read_text(encoding="utf-8"))
required=["YOUTUBE_CLIENT_ID","YOUTUBE_CLIENT_SECRET","YOUTUBE_REFRESH_TOKEN"]
missing=[k for k in required if not os.getenv(k)]
if missing: raise SystemExit("Missing YouTube secrets: "+", ".join(missing))
creds=Credentials(token=None,refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
    token_uri="https://oauth2.googleapis.com/token",client_id=os.environ["YOUTUBE_CLIENT_ID"],
    client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],scopes=["https://www.googleapis.com/auth/youtube.upload"])
creds.refresh(Request())
yt=build("youtube","v3",credentials=creds)
privacy=os.getenv("YOUTUBE_PRIVACY_STATUS","private").lower()
if privacy not in {"private","unlisted","public"}: privacy="private"
body={"snippet":{"title":story["title"][:95],"description":story["description"],
    "tags":["In This Town","Roblox Story","Storytime","Shorts"],"categoryId":"24"},
    "status":{"privacyStatus":privacy}}
media=MediaFileUpload(str(OUT/"short.mp4"),mimetype="video/mp4",chunksize=8*1024*1024,resumable=True)
req=yt.videos().insert(part="snippet,status",body=body,media_body=media)
response=None
while response is None:
    status,response=req.next_chunk()
    if status: print(f"YouTube upload: {int(status.progress()*100)}%")
print("YouTube video:",response.get("id"),"privacy:",privacy)
