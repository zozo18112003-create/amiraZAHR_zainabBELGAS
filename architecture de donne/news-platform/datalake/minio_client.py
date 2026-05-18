from minio import Minio
import json, io
from datetime import datetime

client = Minio(
    "minio:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False
)

def ensure_bucket(bucket):
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)

def save_to_bronze(articles: list):
    ensure_bucket("bronze")
    filename  = f"articles_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    data      = json.dumps(articles, ensure_ascii=False).encode("utf-8")
    client.put_object("bronze", filename, io.BytesIO(data), len(data),
                      content_type="application/json")
    print(f"✅ Sauvegardé dans MinIO Bronze : {filename}")