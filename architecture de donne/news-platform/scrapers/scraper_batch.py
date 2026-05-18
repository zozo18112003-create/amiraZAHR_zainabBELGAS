import requests
from bs4 import BeautifulSoup
from datetime import datetime
import json
import io

# ── SOURCES ──────────────────────────────────────────
SOURCES = [
    {
        "name": "Hespress",
        "url": "https://hespress.com/",
        "article_selector": "div.card",
        "title_selector": "h3",
        "link_selector": "a"
    },
    {
        "name": "BBC",
        "url": "https://www.bbc.com/news",
        "article_selector": "h3",
        "title_selector": "h3",
        "link_selector": "a"
    }
]

# ── SCRAPING ──────────────────────────────────────────
def scrape_site(source):
    articles = []
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(source["url"], timeout=15, headers=headers)
        soup = BeautifulSoup(resp.text, "html.parser")

        for article in soup.select(source["article_selector"])[:20]:
            title_tag = article.select_one(source["title_selector"])
            link_tag  = article.select_one(source["link_selector"])

            if not title_tag:
                continue

            data = {
                "title":      title_tag.get_text(strip=True),
                "url":        link_tag.get("href", "") if link_tag else "",
                "source":     source["name"],
                "scraped_at": datetime.now().isoformat(),
                "content":    "",
                "author":     "",
                "category":   "",
                "language":   ""
            }
            articles.append(data)

        print(f"✅ {source['name']}: {len(articles)} articles")
    except Exception as e:
        print(f"❌ Erreur {source['name']}: {e}")
    return articles

# ── MINIO ─────────────────────────────────────────────
def save_to_minio(articles):
    try:
        from minio import Minio
        client = Minio(
            "minio:9000",
            access_key="minioadmin",
            secret_key="minioadmin",
            secure=False
        )
        if not client.bucket_exists("bronze"):
            client.make_bucket("bronze")

        filename = f"articles_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        data = json.dumps(articles, ensure_ascii=False).encode("utf-8")
        client.put_object("bronze", filename, io.BytesIO(data), len(data),
                          content_type="application/json")
        print(f"✅ Sauvegardé dans MinIO Bronze: {filename}")
    except Exception as e:
        print(f"❌ Erreur MinIO: {e}")

# ── KAFKA ─────────────────────────────────────────────
def send_to_kafka(articles):
    try:
        from kafka import KafkaProducer
        producer = KafkaProducer(
            bootstrap_servers=["kafka:9092"],
            value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8")
        )
        for art in articles:
            producer.send("news-raw", value=art)
        producer.flush()
        print(f"✅ {len(articles)} articles envoyés à Kafka")
    except Exception as e:
        print(f"⚠️ Kafka: {e}")

# ── MAIN ──────────────────────────────────────────────
if __name__ == "__main__":
    all_articles = []

    for source in SOURCES:
        articles = scrape_site(source)
        all_articles.extend(articles)

    print(f"\n📰 Total: {len(all_articles)} articles collectés")

    if all_articles:
        save_to_minio(all_articles)
        send_to_kafka(all_articles)