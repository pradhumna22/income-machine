# tools/youtube_client.py
import os
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from dotenv import load_dotenv

load_dotenv()

class YouTubeClient:
    SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

    def __init__(self):
        creds = Credentials(
            token=None,
            refresh_token=os.getenv("YOUTUBE_REFRESH_TOKEN"),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=os.getenv("YOUTUBE_CLIENT_ID"),
            client_secret=os.getenv("YOUTUBE_CLIENT_SECRET"),
            scopes=self.SCOPES
        )
        creds.refresh(Request())
        self.service = build("youtube", "v3", credentials=creds)

    def upload(self, video_path: str, title: str, description: str,
               tags: list[str], scheduled_time: str | None = None) -> str:
        """Uploads video, returns YouTube video ID."""
        body = {
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "tags": tags[:15],
                "categoryId": "28"  # Science & Technology
            },
            "status": {
                "privacyStatus": "private" if scheduled_time else "public",
                "publishAt": scheduled_time
            }
        }
        media = MediaFileUpload(video_path, chunksize=-1, resumable=True,
                                mimetype="video/mp4")
        request = self.service.videos().insert(
            part=",".join(body.keys()), body=body, media_body=media
        )
        response = request.execute()
        return response["id"]
