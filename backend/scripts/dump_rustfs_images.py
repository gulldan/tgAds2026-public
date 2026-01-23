#!/usr/bin/env python3
"""Dump all images from RustFS to local folder with UUID names."""

import os
from pathlib import Path

import boto3
from botocore.config import Config

# RustFS connection settings (same as docker-compose defaults)
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL", "http://localhost:9000")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY_ID", "rustfsadmin")
S3_SECRET_KEY = os.getenv("S3_SECRET_ACCESS_KEY", "rustfsadmin")
S3_BUCKET = os.getenv("S3_BUCKET", "tgads-banners")
S3_REGION = os.getenv("S3_REGION", "us-east-1")

OUTPUT_DIR = Path(__file__).parent.parent.parent / "img_dump"


def main() -> None:
    """Download all images from RustFS bucket."""
    client = boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT_URL,
        aws_access_key_id=S3_ACCESS_KEY,
        aws_secret_access_key=S3_SECRET_KEY,
        region_name=S3_REGION,
        use_ssl=False,
        config=Config(s3={"addressing_style": "path"}),
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading images to: {OUTPUT_DIR}")

    # List all objects in bucket
    paginator = client.get_paginator("list_objects_v2")
    total = 0
    skipped = 0

    for page in paginator.paginate(Bucket=S3_BUCKET):
        for obj in page.get("Contents", []):
            key = obj["Key"]
            # Extract filename from key (e.g., "banners/uuid.png" -> "uuid.png")
            filename = Path(key).name
            output_path = OUTPUT_DIR / filename

            if output_path.exists():
                print(f"Skipping (exists): {filename}")
                skipped += 1
                continue

            print(f"Downloading: {key} -> {filename}")
            response = client.get_object(Bucket=S3_BUCKET, Key=key)
            output_path.write_bytes(response["Body"].read())
            total += 1

    print(f"\nDone! Downloaded {total} images, skipped {skipped} existing.")


if __name__ == "__main__":
    main()
