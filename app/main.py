from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.books import router as books_router
from app.api.borrowings import router as borrowings_router
from app.api.users import router as users_router
from app.core.config import settings
from app.db.mongodb import close_mongo_connection, connect_to_mongo, get_database


@asynccontextmanager
async def lifespan(_: FastAPI):
    await connect_to_mongo()

    db = get_database()
    await db.books.create_index("isbn", unique=True)
    await db.users.create_index("email", unique=True)
    await db.borrowings.create_index([("user_id", 1), ("book_id", 1), ("returned_at", 1)])

    yield

    await close_mongo_connection()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
)

app.include_router(books_router, prefix="/api/books", tags=["Books"])
app.include_router(users_router, prefix="/api/users", tags=["Users"])
app.include_router(borrowings_router, prefix="/api/borrowings", tags=["Borrowings"])


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
