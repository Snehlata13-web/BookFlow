from datetime import datetime

from fastapi import APIRouter, HTTPException, status

from app.db.mongodb import get_database
from app.repositories.books import BookRepository
from app.repositories.borrowings import BorrowingRepository
from app.repositories.users import UserRepository
from app.schemas.borrowing import BorrowingCreate, BorrowingResponse
from app.utils.object_id import parse_object_id
from app.utils.serializers import serialize_mongo_doc

router = APIRouter()


@router.post("", response_model=BorrowingResponse, status_code=status.HTTP_201_CREATED)
async def create_borrowing(payload: BorrowingCreate):
    db = get_database()
    book_repo = BookRepository(db)
    user_repo = UserRepository(db)
    borrowing_repo = BorrowingRepository(db)

    user_id = parse_object_id(payload.user_id, field_name="user_id")
    book_id = parse_object_id(payload.book_id, field_name="book_id")

    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    book = await book_repo.get(book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")

    if book["available_copies"] <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No available copies for this book.",
        )

    active_record = await borrowing_repo.get_active_for_user_book(user_id, book_id)
    if active_record:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This user already has an active borrowing for this book.",
        )

    borrowing_data = {
        "user_id": user_id,
        "book_id": book_id,
        "borrowed_at": datetime.utcnow(),
        "due_date": datetime.combine(payload.due_date, datetime.min.time()),
        "returned_at": None,
    }

    created = await borrowing_repo.create(borrowing_data)
    await book_repo.update(book_id, {"available_copies": book["available_copies"] - 1})

    return serialize_mongo_doc(created)


@router.get("", response_model=list[BorrowingResponse])
async def list_borrowings():
    repo = BorrowingRepository(get_database())
    records = await repo.list()
    return [serialize_mongo_doc(record) for record in records]


@router.get("/{borrowing_id}", response_model=BorrowingResponse)
async def get_borrowing(borrowing_id: str):
    repo = BorrowingRepository(get_database())
    object_id = parse_object_id(borrowing_id, field_name="borrowing_id")
    record = await repo.get(object_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrowing record not found.")
    return serialize_mongo_doc(record)


@router.put("/{borrowing_id}/return", response_model=BorrowingResponse)
async def return_borrowing(borrowing_id: str):
    db = get_database()
    borrowing_repo = BorrowingRepository(db)
    book_repo = BookRepository(db)

    object_id = parse_object_id(borrowing_id, field_name="borrowing_id")
    record = await borrowing_repo.get(object_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrowing record not found.")

    if record["returned_at"] is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book was already returned.",
        )

    updated_record = await borrowing_repo.mark_returned(object_id)

    related_book = await book_repo.get(record["book_id"])
    if related_book:
        await book_repo.update(record["book_id"], {"available_copies": related_book["available_copies"] + 1})

    return serialize_mongo_doc(updated_record)


@router.delete("/{borrowing_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_borrowing(borrowing_id: str):
    repo = BorrowingRepository(get_database())
    object_id = parse_object_id(borrowing_id, field_name="borrowing_id")
    deleted = await repo.delete(object_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Borrowing record not found.",
        )
    return None
