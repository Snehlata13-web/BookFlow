from datetime import date

from pydantic import BaseModel, Field


class BorrowingCreate(BaseModel):
    user_id: str
    book_id: str
    due_date: date


class BorrowingReturn(BaseModel):
    returned: bool = Field(default=True)


class BorrowingResponse(BaseModel):
    id: str
    user_id: str
    book_id: str
    borrowed_at: str
    due_date: str
    returned_at: str | None
