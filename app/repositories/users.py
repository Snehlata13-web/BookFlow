from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class UserRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.collection = db.users

    async def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        result = await self.collection.insert_one(payload)
        return await self.collection.find_one({"_id": result.inserted_id})

    async def list(self) -> list[dict[str, Any]]:
        return await self.collection.find().to_list(length=1000)

    async def get(self, user_id: ObjectId) -> dict[str, Any] | None:
        return await self.collection.find_one({"_id": user_id})

    async def update(self, user_id: ObjectId, payload: dict[str, Any]) -> dict[str, Any] | None:
        await self.collection.update_one({"_id": user_id}, {"$set": payload})
        return await self.get(user_id)

    async def delete(self, user_id: ObjectId) -> bool:
        result = await self.collection.delete_one({"_id": user_id})
        return result.deleted_count > 0
