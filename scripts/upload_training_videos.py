"""Upload the training videos to the private `training-videos` storage bucket.

docs/Training-Videos-Page-Implementation-Plan.md, section 6. Dev trial
version: Dev only, and the two trial videos are listed here. From step 2 the
list comes from backend/app/domains/training/videos.py.

Without --apply it only says what it would do.

    backend/.venv/Scripts/python.exe scripts/upload_training_videos.py --env dev [--apply]
"""

import argparse
import sys
from pathlib import Path

import httpx
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path.home() / "Desktop" / "Cabio" / "Explainers" / "For Training"
ENV_FILES = {"dev": ROOT / "backend" / ".env"}
BUCKET = "training-videos"

# storage path -> source file
VIDEOS = {
    "everyone/my-work-sales-staff.mp4": "3 My-Work-Sales-Staff.mp4",
    "managers/my-work-manager.mp4": "4 My-Work-Manager.mp4",
}


def check(response: httpx.Response) -> None:
    """Stop on an error, showing Supabase's own reason."""
    if response.is_error:
        print(f"Supabase refused ({response.status_code}): {response.text}")
        response.raise_for_status()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--env", choices=sorted(ENV_FILES), required=True)
    parser.add_argument("--apply", action="store_true", help="create and upload")
    args = parser.parse_args()

    missing = [name for name in VIDEOS.values() if not (SOURCE / name).is_file()]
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
            for path, name in VIDEOS.items():
                print(f"Would upload {name} ({(SOURCE / name).stat().st_size} bytes) to {path}")
            return 0

        if not bucket:
            check(client.post(
                f"{base}/bucket", json={"id": BUCKET, "name": BUCKET, "public": False}
            ))
            print(f"Created private bucket '{BUCKET}'")

        for path, name in VIDEOS.items():
            check(client.post(
                f"{base}/object/{BUCKET}/{path}",
                headers={"Content-Type": "video/mp4", "cache-control": "max-age=60", "x-upsert": "true"},
                content=(SOURCE / name).read_bytes(),
            ))
            print(f"Uploaded {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
