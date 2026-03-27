import sys, os, argparse, logging
from dotenv import load_dotenv
from db import get_connection, ensure_schema, upsert_channels
from youtube_api import fetch_channels, QuotaExhaustedError

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", help="Path to channel IDs file")
    args = parser.parse_args()

    if not args.file or not os.path.exists(args.file):
        print("Error: Provide a valid --file"); sys.exit(1)

    with open(args.file) as f:
        ids = list(set(line.strip() for line in f if line.strip() and not line.startswith("#")))

    conn = get_connection()
    ensure_schema(conn)
    
    try:
        records = fetch_channels(ids)
        affected = upsert_channels(conn, [r.to_tuple() for r in records])
        logging.info(f"Done! Updated {affected} channels.")
    except QuotaExhaustedError:
        logging.critical("API Quota Exhausted.")
        sys.exit(3)
    finally:
        conn.close()

if __name__ == "__main__":
    main()
