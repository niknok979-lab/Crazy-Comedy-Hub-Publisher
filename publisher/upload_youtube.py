import json, os
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

root=Path(__file__).resolve().parents[1]
video=max((root/"output").glob("crazy_comedy_*.mp4"),key=lambda p:p.stat().st_mtime)
meta={}
for line in (root/"output"/"metadata.txt").read_text(encoding="utf-8").splitlines():
    if "=" in line:
        k,v=line.split("=",1); meta[k]=v
client_info=json.loads(os.environ["YOUTUBE_CLIENT_SECRET_JSON"])
client=client_info.get("installed") or client_info.get("web")
if not client: raise RuntimeError("OAuth JSON needs an installed or web client.")
creds=Credentials(token=None,refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],token_uri=client["token_uri"],client_id=client["client_id"],client_secret=client["client_secret"],scopes=["https://www.googleapis.com/auth/youtube.upload"])
creds.refresh(Request())
yt=build("youtube","v3",credentials=creds)
body={"snippet":{"title":meta.get("TITLE","Crazy Comedy Hub #shorts"),"description":meta.get("DESCRIPTION","#shorts #comedy"),"categoryId":"23","tags":["shorts","comedy","funny","Crazy Comedy Hub"]},"status":{"privacyStatus":os.getenv("YOUTUBE_PRIVACY_STATUS","unlisted"),"selfDeclaredMadeForKids":False}}
result=yt.videos().insert(part="snippet,status",body=body,media_body=MediaFileUpload(str(video),mimetype="video/mp4",resumable=True)).execute()
print("YOUTUBE_URL=https://youtu.be/"+result["id"])
