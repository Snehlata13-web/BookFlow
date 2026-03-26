from datetime import datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class BorrowingRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.collection = db.borrowings

    async def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        result = await self.collection.insert_one(payload)
        return await self.collection.find_one({"_id": result.inserted_id})

    async def list(self) -> list[dict[str, Any]]:
        return await self.collection.find().to_list(length=1000)

    async def get(self, borrowing_id: ObjectId) -> dict[str, Any] | None:
        return await self.collection.find_one({"_id": borrowing_id})

    async def get_active_for_user_book(self, user_id: ObjectId, book_id: ObjectId) -> dict[str, Any] | None:
        return await self.collection.find_one(
            {"user_id": user_id, "book_id": book_id, "returned_at": None}
        )

    async def mark_returned(self, borrowing_id: ObjectId) -> dict[str, Any] | None:
        await self.collection.update_one(
            {"_id": borrowing_id},
            {"$set": {"returned_at": datetime.utcnow()}},
        )
        return await self.get(borrowing_id)

    async def delete(self, borrowing_id: ObjectId) -> bool:
        result = await self.collection.delete_one({"_id": borrowing_id})
        return result.deleted_count > 0
