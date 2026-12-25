import re
from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo import DESCENDING, ReturnDocument

from app.db.mongo import Database

Doc = dict[str, Any]


def public_filter(now: datetime) -> Doc:
    """Visible to visitors: published, and not scheduled for later."""
    return {"status": "published", "published_at": {"$lte": now}}


class ArticleRepository:
    def __init__(self, db: Database):
        self.col = db.articles

    async def search(
        self,
        base: Doc,
        *,
        q: str | None = None,
        category: str | None = None,
        tag: str | None = None,
        skip: int = 0,
        limit: int = 10,
        sort: str = "published_at",
    ) -> tuple[list[Doc], int]:
        query = dict(base)
        if category:
            query["category"] = category
        if tag:
            query["tags"] = {"$regex": f"^{re.escape(tag)}$", "$options": "i"}
        if q:
            pattern = {"$regex": re.escape(q), "$options": "i"}
            query["$or"] = [{"title": pattern}, {"description": pattern}, {"tags": pattern}]
        cursor = (
            self.col.find(query).sort([(sort, DESCENDING), ("_id", DESCENDING)]).skip(skip)
        ).limit(limit)
        return await cursor.to_list(), await self.col.count_documents(query)

    async def get(self, article_id: ObjectId) -> Doc | None:
        return await self.col.find_one({"_id": article_id})

    async def find_public(self, slug: str, now: datetime) -> Doc | None:
        return await self.col.find_one({"slug": slug, **public_filter(now)})

    async def related(self, article: Doc, now: datetime, limit: int) -> list[Doc]:
        cursor = (
            self.col.find(
                {
                    **public_filter(now),
                    "_id": {"$ne": article["_id"]},
                    "$or": [
                        {"category": article["category"]},
                        {"tags": {"$in": article["tags"]}},
                    ],
                }
            )
            .sort("published_at", DESCENDING)
            .limit(limit)
        )
        return await cursor.to_list()

    async def slug_taken(self, slug: str, exclude: ObjectId | None) -> bool:
        return await self.col.find_one({"slug": slug, "_id": {"$ne": exclude}}) is not None

    async def insert(self, doc: Doc) -> Doc:
        result = await self.col.insert_one(doc)
        return {**doc, "_id": result.inserted_id}

    async def update(self, article_id: ObjectId, changes: Doc) -> Doc | None:
        return await self.col.find_one_and_update(
            {"_id": article_id}, {"$set": changes}, return_document=ReturnDocument.AFTER
        )

    async def delete(self, article_id: ObjectId) -> bool:
        return (await self.col.delete_one({"_id": article_id})).deleted_count == 1

    async def count(self, query: Doc) -> int:
        return await self.col.count_documents(query)

    async def count_by_category(self, now: datetime) -> dict[str, int]:
        cursor = await self.col.aggregate(
            [{"$match": public_filter(now)}, {"$group": {"_id": "$category", "n": {"$sum": 1}}}]
        )
        return {row["_id"]: row["n"] async for row in cursor}
