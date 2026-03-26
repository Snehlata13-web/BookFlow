from pydantic import BaseModel, Field


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=120)
    isbn: str = Field(..., min_length=10, max_length=20)
    published_year: int = Field(..., ge=1000, le=9999)
    total_copies: int = Field(..., ge=1)


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, min_length=1, max_length=120)
    isbn: str | None = Field(default=None, min_length=10, max_length=20)
    published_year: int | None = Field(default=None, ge=1000, le=9999)
    total_copies: int | None = Field(default=None, ge=1)


class BookResponse(BaseModel):
    id: str
    title: str
    author: str
    isbn: str
    published_year: int
    total_copies: int
    available_copies: int
