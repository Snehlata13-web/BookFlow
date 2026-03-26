from pymongo.errors import DuplicateKeyError
from fastapi import APIRouter, HTTPException, status

from app.db.mongodb import get_database
from app.repositories.users import UserRepository
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.utils.object_id import parse_object_id
from app.utils.serializers import serialize_mongo_doc

router = APIRouter()


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate):
    repo = UserRepository(get_database())
    try:
        created = await repo.create(payload.model_dump())
    except DuplicateKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        ) from exc

    return serialize_mongo_doc(created)


@router.get("", response_model=list[UserResponse])
async def list_users():
    repo = UserRepository(get_database())
    users = await repo.list()
    return [serialize_mongo_doc(user) for user in users]


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    repo = UserRepository(get_database())
    object_id = parse_object_id(user_id, field_name="user_id")
    user = await repo.get(object_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    return serialize_mongo_doc(user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: str, payload: UserUpdate):
    repo = UserRepository(get_database())
    object_id = parse_object_id(user_id, field_name="user_id")

    existing = await repo.get(object_id)
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    updates = payload.model_dump(exclude_none=True)
    if not updates:
        return serialize_mongo_doc(existing)

    try:
        updated = await repo.update(object_id, updates)
    except DuplicateKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email already exists.",
        ) from exc

    return serialize_mongo_doc(updated)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str):
    repo = UserRepository(get_database())
    object_id = parse_object_id(user_id, field_name="user_id")
    deleted = await repo.delete(object_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    return None
