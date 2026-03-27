import logging
import os
import psycopg2
from psycopg2.extras import execute_values

logger = logging.getLogger(__name__)

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS youtube_channels (
    channel_id       TEXT PRIMARY KEY,
    channel_name     TEXT NOT NULL,
    subscriber_count BIGINT,
    view_count       BIGINT,
    video_count      INTEGER,
    description      TEXT,
    country          TEXT,
    custom_url       TEXT,
    published_at     TIMESTAMPTZ,
    fetched_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""

UPSERT_SQL = """
INSERT INTO youtube_channels (
    channel_id, channel_name, subscriber_count,
    view_count, video_count, description,
    country, custom_url, published_at, fetched_at
)
VALUES %s
ON CONFLICT (channel_id) DO UPDATE SET
    channel_name     = EXCLUDED.channel_name,
    subscriber_count = EXCLUDED.subscriber_count,
    view_count       = EXCLUDED.view_count,
    video_count      = EXCLUDED.video_count,
    description      = EXCLUDED.description,
    country          = EXCLUDED.country,
    custom_url       = EXCLUDED.custom_url,
    published_at     = EXCLUDED.published_at,
    fetched_at       = EXCLUDED.fetched_at,
    updated_at       = NOW();
"""

def get_connection():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", 5432)),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"]
    )

def ensure_schema(conn):
    with conn.cursor() as cur:
        cur.execute(CREATE_TABLE_SQL)
    conn.commit()

def upsert_channels(conn, records):
    if not records: return 0
    with conn.cursor() as cur:
        execute_values(cur, UPSERT_SQL, records)
    conn.commit()
    return len(records)
