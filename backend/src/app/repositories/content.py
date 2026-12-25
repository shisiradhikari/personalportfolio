"""Small collections: categories, the single profile document, and subscriptions."""

from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING, ReturnDocument

from app.db.mongo import Database

Doc = dict[str, Any]
PROFILE_ID = "main"


class CategoryRepository:
    def __init__(self, db: Database):
        self.col = db.categories

    async def list(self) -> list[Doc]:
        return await self.col.find().sort("order", ASCENDING).to_list()

    async def exists(self, slug: str) -> bool:
        return await self.col.find_one({"slug": slug}) is not None


class ProfileRepository:
    def __init__(self, db: Database):
        self.col = db.profile

    async def get(self) -> Doc | None:
        return await self.col.find_one({"_id": PROFILE_ID})

    async def save(self, profile: Doc) -> Doc:
        return await self.col.find_one_and_replace(
            {"_id": PROFILE_ID}, profile, upsert=True, return_document=ReturnDocument.AFTER
        )


class SubscriptionRepository:
    def __init__(self, db: Database):
        self.col = db.subscriptions

    async def add(self, email: str, source: str, now: datetime) -> None:
        # $setOnInsert makes a repeat signup a no-op.
        await self.col.update_one(
            {"email": email},
            {"$setOnInsert": {"source": source, "subscribed_at": now}},
            upsert=True,
        )

    async def list(self) -> list[Doc]:
        return await self.col.find().sort("subscribed_at", DESCENDING).to_list()

    async def delete(self, subscription_id: ObjectId) -> bool:
        return (await self.col.delete_one({"_id": subscription_id})).deleted_count == 1

    async def count(self, since: datetime | None = None) -> int:
        return await self.col.count_documents({"subscribed_at": {"$gte": since}} if since else {})
