import os
from fastapi import FastAPI
import redis

app = FastAPI(title="News API")

APP_NAME = os.getenv("APP_NAME", "news-api")
ENVIRONMENT = os.getenv("ENVIRONMENT", "local")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "")

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    password=REDIS_PASSWORD or None,
    decode_responses=True,
)


@app.get("/")
def root():
    return {
        "application": APP_NAME,
        "environment": ENVIRONMENT,
        "message": "News API is running",
    }


@app.get("/health")
def health():
    try:
        redis_client.ping()
        redis_status = "connected"
    except Exception as e:
        redis_status = f"error: {str(e)}"

    return {
        "status": "healthy",
        "redis": redis_status,
    }


@app.post("/articles")
def create_article(title: str, source: str):
    article_id = redis_client.incr("article:id")

    redis_client.hset(
        f"article:{article_id}",
        mapping={
            "title": title,
            "source": source,
        },
    )

    return {
        "id": article_id,
        "title": title,
        "source": source,
    }


@app.get("/articles")
def get_articles():
    articles = []

    keys = redis_client.keys("article:*")

    for key in keys:
        if key == "article:id":
            continue

        article = redis_client.hgetall(key)

        if article:
            articles.append(
                {
                    "id": key.split(":")[1],
                    "title": article.get("title"),
                    "source": article.get("source"),
                }
            )

    return {
        "count": len(articles),
        "articles": articles,
    }