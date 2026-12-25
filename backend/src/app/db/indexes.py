from pymongo import ASCENDING, DESCENDING

from app.db.mongo import Database


async def ensure_indexes(db: Database) -> None:
    await db.articles.create_index("slug", unique=True)
    await db.articles.create_index([("status", ASCENDING), ("published_at", DESCENDING)])
    await db.articles.create_index("category")
    await db.articles.create_index("tags")
    await db.categories.create_index("slug", unique=True)
    await db.users.create_index("email", unique=True)
    await db.subscriptions.create_index("email", unique=True)
