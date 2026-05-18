import json
import io
import os
from minio import Minio
from datetime import datetime
import psycopg2
from collections import Counter

# Connexions
MINIO_HOST    = os.getenv("MINIO_HOST",    "localhost:9000")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")

minio = Minio(MINIO_HOST, access_key="minioadmin",
              secret_key="minioadmin", secure=False)

conn = psycopg2.connect(
    host=POSTGRES_HOST, dbname="newsdb",
    user="newsuser", password="newspass"
)

def process():
    cursor = conn.cursor()

    # Lire Silver
    data = minio.get_object("silver", "cleaned_articles.json")
    articles = json.loads(data.read())
    print(f"📥 {len(articles)} articles lus depuis Silver")

    # Insérer dans table articles
    for art in articles:
        try:
            cursor.execute("""
                INSERT INTO articles (title, content, author, source, url, category, language, scraped_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (url) DO NOTHING
            """, (
                art.get("title", ""),
                art.get("content", ""),
                art.get("author", ""),
                art.get("source", ""),
                art.get("url", ""),
                art.get("category", ""),
                art.get("language", ""),
                art.get("scraped_at", datetime.now().isoformat())
            ))
        except Exception as e:
            print(f"⚠️ {e}")

    # Articles par source
    counter = Counter(a["source"] for a in articles)
    for source, count in counter.items():
        cursor.execute("""
            INSERT INTO articles_par_source (source, count, date)
            VALUES (%s, %s, %s)
            ON CONFLICT (source, date) DO UPDATE SET count = EXCLUDED.count
        """, (source, count, datetime.now().date()))

    print(f"✅ Articles par source: {dict(counter)}")

    # Top mots-clés
    stopwords = {"le","la","les","de","du","et","en","un","une","à","pour","par","sur","au","aux"}
    all_words = []
    for a in articles:
        all_words.extend(a["title"].lower().split())

    word_freq = Counter(w for w in all_words
                        if w not in stopwords and len(w) > 3)

    for word, freq in word_freq.most_common(20):
        cursor.execute("""
            INSERT INTO top_keywords (keyword, frequency, date)
            VALUES (%s, %s, %s)
            ON CONFLICT (keyword, date) DO UPDATE SET frequency = EXCLUDED.frequency
        """, (word, freq, datetime.now().date()))

    print(f"✅ Top mots-clés insérés: {word_freq.most_common(5)}")

    # Articles par jour
    cursor.execute("""
        INSERT INTO articles_par_jour (date, count)
        VALUES (%s, %s)
        ON CONFLICT (date) DO UPDATE SET count = EXCLUDED.count
    """, (datetime.now().date(), len(articles)))

    conn.commit()
    cursor.close()
    print("✅ Données Gold chargées dans PostgreSQL !")

if __name__ == "__main__":
    process()