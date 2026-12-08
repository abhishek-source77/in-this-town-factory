import os, time, json, mimetypes
from pathlib import Path
import boto3, requests
from botocore.config import Config

ROOT=Path(__file__).resolve().parents[1]; video=ROOT/"output"/"short.mp4"
required=["IG_USER_ID","IG_ACCESS_TOKEN","R2_ACCOUNT_ID","R2_ACCESS_KEY_ID","R2_SECRET_ACCESS_KEY","R2_BUCKET","R2_PUBLIC_BASE_URL"]
missing=[k for k in required if not os.getenv(k)]
if missing: raise SystemExit("Instagram/R2 setup incomplete; missing: "+", ".join(missing))
version=os.getenv("IG_GRAPH_VERSION","v25.0")
base=f"https://graph.facebook.com/{version}"
bucket=os.environ["R2_BUCKET"]
key=f"reels/in-this-town-{int(time.time())}.mp4"
s3=boto3.client("s3",endpoint_url=f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
    aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
    region_name="auto",config=Config(signature_version="s3v4"))
s3.upload_file(str(video),bucket,key,ExtraArgs={"ContentType":"video/mp4"})
video_url=os.environ["R2_PUBLIC_BASE_URL"].rstrip("/")+"/"+key

# Create Reel container
r=requests.post(f"{base}/{os.environ['IG_USER_ID']}/media",data={
    "media_type":"REELS","video_url":video_url,
    "caption":json.loads((ROOT/"output"/"story.json").read_text())["description"],
    "share_to_feed":"true","access_token":os.environ["IG_ACCESS_TOKEN"]},timeout=60)
r.raise_for_status(); container=r.json()["id"]
# Wait for Meta's fetch/transcode to finish.
for _ in range(30):
    q=requests.get(f"{base}/{container}",params={"fields":"status_code,status","access_token":os.environ["IG_ACCESS_TOKEN"]},timeout=30)
    q.raise_for_status(); status=q.json().get("status_code")
    print("Instagram container status:",status)
    if status=="FINISHED": break
    if status=="ERROR": raise RuntimeError("Instagram media container processing failed.")
    time.sleep(20)
else:
    raise TimeoutError("Instagram processing did not finish within 10 minutes.")
p=requests.post(f"{base}/{os.environ['IG_USER_ID']}/media_publish",
    data={"creation_id":container,"access_token":os.environ["IG_ACCESS_TOKEN"]},timeout=60)
p.raise_for_status()
print("Instagram Reel published:",p.json().get("id"))
