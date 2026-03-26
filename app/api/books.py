from pymongo.errors import DuplicateKeyError
from fastapi import APIRouter, HTTPException, status

from app.db.mongodb import get_database
from app.repositories.books import BookRepository
from app.schemas.book import BookCreate, BookResponse, BookUpdate
from app.utils.object_id import parse_object_id
from app.utils.serializers import serialize_mongo_doc

router = APIRouter()


@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(payload: BookCreate):
    repo = BookRepository(get_database())
    book_data = payload.model_dump()
    book_data["available_copies"] = payload.total_copies

    try:
        created = await repo.create(book_data)
    except DuplicateKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A book with this ISBN already exists.",
        ) from exc

    return serialize_mongo_doc(created)


@router.get("", response_model=list[BookResponse])
async def list_books():
    repo = BookRepository(get_database())
    books = await repo.list()
    return [serialize_mongo_doc(book) for book in books]


@router.get("/{book_id}", response_model=BookResponse)
async def get_book(book_id: str):
    repo = BookRepository(get_database())
    object_id = parse_object_id(book_id, field_name="book_id")
    book = await repo.get(object_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")
    return serialize_mongo_doc(book)


@router.put("/{book_id}", response_model=BookResponse)
async def update_book(book_id: str, payload: BookUpdate):
    repo = BookRepository(get_database())
    object_id = parse_object_id(book_id, field_name="book_id")
    existing = await repo.get(object_id)
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")

    updates = payload.model_dump(exclude_none=True)
    if "total_copies" in updates:
        diff = updates["total_copies"] - existing["total_copies"]
        updates["available_copies"] = max(0, existing["available_copies"] + diff)

    if not updates:
        return serialize_mongo_doc(existing)

    try:
        updated = await repo.update(object_id, updates)
    except DuplicateKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A book with this ISBN already exists.",
        ) from exc

    return serialize_mongo_doc(updated)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: str):
    repo = BookRepository(get_database())
    object_id = parse_object_id(book_id, field_name="book_id")
    deleted = await repo.delete(object_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")
    return None
