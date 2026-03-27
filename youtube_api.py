import logging
import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)

class QuotaExhaustedError(RuntimeError): pass

@dataclass()
class ChannelRecord:
    channel_id: str; channel_name: str; subscriber_count: int; view_count: int
    video_count: int; description: str; country: str; custom_url: str
    published_at: datetime; fetched_at: datetime

    def to_tuple(self):
        return (self.channel_id, self.channel_name, self.subscriber_count,
                self.view_count, self.video_count, self.description,
                self.country, self.custom_url, self.published_at, self.fetched_at)

def fetch_channels(channel_ids):
    api_key = os.environ.get("YOUTUBE_API_KEY")
    service = build("youtube", "v3", developerKey=api_key, cache_discovery=False)
    results = []
    fetched_at = datetime.now(timezone.utc)
    
    for i in range(0, len(channel_ids), 50):
        batch = channel_ids[i:i+50]
        try:
            res = service.channels().list(part="snippet,statistics", id=",".join(batch)).execute()
            for item in res.get("items", []):
                stats = item.get("statistics", {})
                snip = item.get("snippet", {})
                results.append(ChannelRecord(
                    channel_id=item["id"],
                    channel_name=snip.get("title", ""),
                    subscriber_count=int(stats.get("subscriberCount", 0)),
                    view_count=int(stats.get("viewCount", 0)),
                    video_count=int(stats.get("videoCount", 0)),
                    description=snip.get("description", ""),
                    country=snip.get("country"),
                    custom_url=snip.get("customUrl"),
                    published_at=snip.get("publishedAt"),
                    fetched_at=fetched_at
                ))
        except HttpError as e:
            if "quotaExceeded" in str(e): raise QuotaExhaustedError("Quota hit!")
            logger.error(f"API Error: {e}")
    return results
