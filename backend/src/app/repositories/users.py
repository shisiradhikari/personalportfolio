from typing import Any

from bson import ObjectId

from app.db.mongo import Database

Doc = dict[str, Any]


class UserRepository:
    def __init__(self, db: Database):
        self.col = db.users

    async def find_by_email(self, email: str) -> Doc | None:
        return await self.col.find_one({"email": email.lower()})

    async def get_active(self, user_id: str) -> Doc | None:
        if not ObjectId.is_valid(user_id):
            return None
        return await self.col.find_one({"_id": ObjectId(user_id), "is_active": True})

    async def any(self) -> bool:
        return await self.col.find_one({}, {"_id": 1}) is not None

    async def insert(self, doc: Doc) -> None:
        await self.col.insert_one(doc)

    async def revoke_tokens(self, user_id: ObjectId) -> None:
        await self.col.update_one({"_id": user_id}, {"$inc": {"token_version": 1}})

    async def set_password(self, email: str, password_hash: str) -> bool:
        result = await self.col.update_one(
            {"email": email.lower()},
            {"$set": {"password_hash": password_hash}, "$inc": {"token_version": 1}},
        )
        return result.matched_count == 1
