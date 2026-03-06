from __future__ import annotations

import boto3
from botocore.client import BaseClient
from botocore.exceptions import ClientError

from core.config import settings

_bucket_ready = False

def get_s3_client() -> BaseClient:
    return boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT,
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
        region_name=settings.S3_REGION,
        use_ssl=settings.S3_SECURE,
    )

def ensure_bucket(client: BaseClient, bucket: str) -> None:
    try:
        client.head_bucket(Bucket=bucket)
    except ClientError:
        client.create_bucket(Bucket=bucket)

def ensure_bucket_once() -> None:
    global _bucket_ready
    if _bucket_ready:
        return
    client = get_s3_client()
    ensure_bucket(client, settings.S3_BUCKET)
    _bucket_ready = True

def upload_bytes(
    client: BaseClient,
    bucket: str,
    key: str,
    data: bytes,
    content_type: str | None = None,
) -> None:
    extra: dict[str, str] = {}
    if content_type:
        extra["ContentType"] = content_type
    client.put_object(Bucket=bucket, Key=key, Body=data, **extra)

def get_bytes(client: BaseClient, bucket: str, key: str) -> bytes:
    obj = client.get_object(Bucket=bucket, Key=key)
    return obj["Body"].read()

def delete_object(client: BaseClient, bucket: str, key: str) -> None:
    client.delete_object(Bucket=bucket, Key=key)

def build_s3_uri(bucket: str, key: str) -> str:
    return f"s3://{bucket}/{key}"

def generate_presigned_get(client: BaseClient, bucket: str, key: str, expires_in: int = 900) -> str:
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=expires_in,
    )
