#!/usr/bin/env python3
"""Upload a video (+thumbnail, captions) to YouTube via the Data API v3.

One-time setup: see SKILL.md (Google Cloud project -> enable YouTube Data API v3 -> OAuth desktop client
-> save as client_secret.json). First run opens a browser to authorise; token is cached in token.json.

  python upload.py video.mp4 --title "..." --description-file desc.txt --tags "a,b,c" \
      --thumbnail thumb.jpg --privacy private [--publish-at 2026-12-05T14:00:00Z] [--captions captions.srt --lang en]
"""
import argparse, sys, time
from pathlib import Path

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]


def service(secret, token):
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        sys.exit("pip install google-api-python-client google-auth-oauthlib")
    creds = Credentials.from_authorized_user_file(token, SCOPES) if Path(token).exists() else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds = InstalledAppFlow.from_client_secrets_file(secret, SCOPES).run_local_server(port=0)
        Path(token).write_text(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--title", required=True)
    ap.add_argument("--description-file"); ap.add_argument("--description", default="")
    ap.add_argument("--tags", default=""); ap.add_argument("--category", default="22", help="22=People&Blogs, 27=Education, 28=Sci&Tech")
    ap.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    ap.add_argument("--publish-at", help="RFC3339 UTC; forces private until then")
    ap.add_argument("--thumbnail"); ap.add_argument("--captions"); ap.add_argument("--lang", default="en")
    ap.add_argument("--playlist", help="optional playlist ID to add the video to")
    ap.add_argument("--ai-content", action="store_true", help="disclose synthetic/altered media per YouTube policy")
    ap.add_argument("--made-for-kids", action="store_true")
    ap.add_argument("--secret", default="client_secret.json"); ap.add_argument("--token", default="token.json")
    a = ap.parse_args()
    from googleapiclient.http import MediaFileUpload
    yt = service(a.secret, a.token)
    desc = Path(a.description_file).read_text(encoding="utf-8") if a.description_file else a.description
    status = {"privacyStatus": "private" if a.publish_at else a.privacy, "selfDeclaredMadeForKids": a.made_for_kids}
    if a.ai_content:
        status["containsSyntheticMedia"] = True
    if a.publish_at:
        status["publishAt"] = a.publish_at
    body = {"snippet": {"title": a.title[:100], "description": desc[:5000], "categoryId": a.category,
                        "tags": [t.strip() for t in a.tags.split(",") if t.strip()], "defaultLanguage": a.lang},
            "status": status}
    req = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(a.video, chunksize=-1, resumable=True))
    resp, retries = None, 0
    while resp is None:
        try:
            prog, resp = req.next_chunk()
            retries = 0
            if prog: print(f"Uploading {int(prog.progress() * 100)}%")
        except Exception as exc:
            retries += 1
            if retries > 3:
                raise
            print(f"Upload chunk retry {retries}/3 ({exc})...", file=sys.stderr)
            time.sleep(2 ** retries)
    vid = resp["id"]
    print(f"Uploaded: https://youtu.be/{vid}  (privacy: {status['privacyStatus']})")
    if a.thumbnail:
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(a.thumbnail)).execute(); print("Thumbnail set")
    if a.captions:
        yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": a.lang, "name": a.lang}},
                             media_body=MediaFileUpload(a.captions)).execute(); print("Captions uploaded")
    if a.playlist:
        yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": a.playlist,
            "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute(); print("Added to playlist", a.playlist)


if __name__ == "__main__":
    main()
