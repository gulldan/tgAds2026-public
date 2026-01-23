"""S3-compatible object storage for banner images.

Provides async upload/delete operations with automatic bucket management.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import anyio
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

from .config import settings


@dataclass(frozen=True)
class StoredObject:
    """Represents an object stored in S3."""

    key: str
    url: str


class ObjectStore:
    """S3-compatible object storage client."""

    def __init__(self) -> None:
        """Initialize S3 client with configured settings."""
        self._bucket = settings.s3_bucket
        self._region = settings.s3_region
        addressing = "path" if settings.s3_path_style else "virtual"
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url,
            aws_access_key_id=settings.s3_access_key_id,
            aws_secret_access_key=settings.s3_secret_access_key,
            region_name=self._region,
            use_ssl=settings.s3_use_ssl,
            config=Config(s3={"addressing_style": addressing}),
        )

    def _public_read_policy(self) -> str:
        """Generate S3 bucket policy for public read access."""
        prefix = settings.s3_prefix.strip("/")
        resource = f"arn:aws:s3:::{self._bucket}/{prefix}/*" if prefix else f"arn:aws:s3:::{self._bucket}/*"
        policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Sid": "PublicRead",
                    "Effect": "Allow",
                    "Principal": "*",
                    "Action": ["s3:GetObject"],
                    "Resource": [resource],
                }
            ],
        }
        return json.dumps(policy)

    async def ensure_bucket(self) -> None:
        """Ensure the S3 bucket exists, creating it if necessary."""
        if not settings.s3_bucket_auto_create:
            return

        def _ensure() -> None:
            try:
                self._client.head_bucket(Bucket=self._bucket)
            except ClientError as exc:
                code = exc.response.get("Error", {}).get("Code")
                if code not in ("404", "NoSuchBucket", "NotFound"):
                    raise
            else:
                if settings.s3_public_read:
                    self._client.put_bucket_policy(Bucket=self._bucket, Policy=self._public_read_policy())
                return

            args = {"Bucket": self._bucket}
            if self._region and self._region != "us-east-1":
                args["CreateBucketConfiguration"] = {"LocationConstraint": self._region}
            self._client.create_bucket(**args)
            if settings.s3_public_read:
                self._client.put_bucket_policy(Bucket=self._bucket, Policy=self._public_read_policy())

        for attempt in range(settings.s3_init_retries):
            try:
                await anyio.to_thread.run_sync(_ensure)
                return
            except Exception:
                if attempt == settings.s3_init_retries - 1:
                    raise
                await anyio.sleep(settings.s3_init_delay_seconds)

    def build_key(self, banner_id: str, extension: str) -> str:
        """Build S3 object key from banner ID and file extension."""
        prefix = settings.s3_prefix.strip("/")
        if prefix:
            return f"{prefix}/{banner_id}.{extension}"
        return f"{banner_id}.{extension}"

    def public_url(self, key: str) -> str:
        """Get public URL for an object key."""
        base = settings.s3_public_url.strip() or settings.s3_endpoint_url
        return f"{base.rstrip('/')}/{self._bucket}/{key}"

    async def upload(self, key: str, payload: bytes, content_type: str) -> StoredObject:
        """Upload object to S3 and return stored object info."""

        def _upload() -> None:
            object_acl = settings.s3_object_acl.strip()
            if not object_acl and settings.s3_public_read:
                object_acl = "public-read"
            extra_args = {"ACL": object_acl} if object_acl else {}
            self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=payload,
                ContentType=content_type,
                **extra_args,
            )

        await anyio.to_thread.run_sync(_upload)
        return StoredObject(key=key, url=self.public_url(key))

    async def delete(self, key: str) -> None:
        """Delete an object from S3."""

        def _delete() -> None:
            self._client.delete_object(Bucket=self._bucket, Key=key)

        await anyio.to_thread.run_sync(_delete)

    async def download(self, key: str) -> bytes:
        """Download an object from S3 and return its bytes."""

        def _download() -> bytes:
            response = self._client.get_object(Bucket=self._bucket, Key=key)
            return response["Body"].read()

        return await anyio.to_thread.run_sync(_download)
