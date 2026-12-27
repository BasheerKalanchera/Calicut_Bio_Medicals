"""Upload the training videos to the private `training-videos` storage bucket.

docs/Training-Videos-Page-Implementation-Plan.md, section 6.
Where each file goes comes from backend/app/domains/training/videos.py.

Without --apply it only says what it would do.

    backend/.venv/Scripts/python.exe scripts/upload_training_videos.py --env dev|uat [--only <key>] [--apply]
"""

import argparse
import sys
from pathlib import Path

import httpx
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.domains.training.videos import VIDEOS  # noqa: E402

SOURCE = Path.home() / "Desktop" / "Cabio" / "Explainers" / "For Training"
ENV_FILES = {"dev": ROOT / "backend" / ".env", "uat": ROOT / "backend" / ".env.uat"}
BUCKET = "training-videos"

# video key -> source file
FILES = {
    "your-quarter-target": "1 Target setting.mp4",
    "plan-your-quarter": "2 Planning.mp4",
    "managers-own-plan": "7-Managers-Own-Plan.mp4",
    "my-work-sales-staff": "3 My-Work-Sales-Staff.mp4",
    "my-work-manager": "4 My-Work-Manager.mp4",
    "review-your-quarter": "5 Quarter-Review-Sales-Staff.mp4",
    "review-team-quarter": "6 Quarter-Review-Manager.mp4",
}


def check(response: httpx.Response) -> None:
    """Stop on an error, showing Supabase's own reason."""
    if response.is_error:
        print(f"Supabase refused ({response.status_code}): {response.text}")
        response.raise_for_status()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--env", choices=sorted(ENV_FILES), required=True)
    parser.add_argument("--only", choices=[v.key for v in VIDEOS], help="upload one video")
    parser.add_argument("--apply", action="store_true", help="create and upload")
    args = parser.parse_args()

    unnamed = [v.key for v in VIDEOS if args.only in (None, v.key) and v.key not in FILES]
    if unnamed:
        print(f"No source file named in FILES (this script) for: {', '.join(unnamed)}")
        return 1

    uploads = [
        (v.path, SOURCE / FILES[v.key]) for v in VIDEOS if args.only in (None, v.key)
    ]
    missing = [source.name for _, source in uploads if not source.is_file()]
    if missing:
        print(f"Not found in {SOURCE}: {', '.join(missing)}")
        return 1

    env = dotenv_values(ENV_FILES[args.env])
    base = f"{env['SUPABASE_URL'].rstrip('/')}/storage/v1"
    key = env["SUPABASE_SERVICE_ROLE_KEY"]
    headers = {"apikey": key, "Authorization": f"Bearer {key}"}
    print(f"{args.env}: {base}")

    with httpx.Client(headers=headers, timeout=120.0) as client:
        buckets = client.get(f"{base}/bucket")
        check(buckets)
        bucket = next((b for b in buckets.json() if b["id"] == BUCKET), None)
        if bucket and bucket["public"]:
            print(f"Stopped: bucket '{BUCKET}' exists and is public.")
            return 1

        if not args.apply:
            print(f"Bucket '{BUCKET}': {'exists, private' if bucket else 'would be created, private'}")
            for path, source in uploads:
                print(f"Would upload {source.name} ({source.stat().st_size} bytes) to {path}")
            return 0

        if not bucket:
            check(client.post(
                f"{base}/bucket", json={"id": BUCKET, "name": BUCKET, "public": False}
            ))
            print(f"Created private bucket '{BUCKET}'")

        for path, source in uploads:
            check(client.post(
                f"{base}/object/{BUCKET}/{path}",
                headers={"Content-Type": "video/mp4", "cache-control": "max-age=60", "x-upsert": "true"},
                content=source.read_bytes(),
            ))
            print(f"Uploaded {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
