import json
import io
import re
from minio import Minio
from datetime import datetime

client = Minio("localhost:9000", access_key="minioadmin",
               secret_key="minioadmin", secure=False)

def clean_text(text):
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def detect_language(text):
    try:
        from langdetect import detect
        return detect(text)
    except:
        return "unknown"

def process():
    # Lire depuis Bronze
    objects = list(client.list_objects("bronze"))
    all_articles = []

    for obj in objects:
        data = client.get_object("bronze", obj.object_name)
        articles = json.loads(data.read())
        all_articles.extend(articles)

    print(f"📥 {len(all_articles)} articles lus depuis Bronze")

    # Nettoyer
    cleaned = []
    seen_titles = set()

    for art in all_articles:
        title = clean_text(art.get("title", ""))
        if not title or title in seen_titles:
            continue
        seen_titles.add(title)

        art["title"]    = title
        art["content"]  = clean_text(art.get("content", ""))
        art["language"] = detect_language(title)
        cleaned.append(art)

    print(f"✅ {len(cleaned)} articles nettoyés")

    # Sauvegarder dans Silver
    if not client.bucket_exists("silver"):
        client.make_bucket("silver")

    data = json.dumps(cleaned, ensure_ascii=False).encode("utf-8")
    client.put_object("silver", "cleaned_articles.json",
                      io.BytesIO(data), len(data))
    print("✅ Sauvegardé dans MinIO Silver")

if __name__ == "__main__":
    process()