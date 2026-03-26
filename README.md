# BookFlow - FastAPI + MongoDB Backend

BookFlow is a modular RESTful backend for managing books, users, and borrowing records.

## Tech Stack

- Python
- FastAPI
- MongoDB (Motor async driver)
- Pydantic

## Features

- Modular architecture with separated API, schema, repository, and DB layers
- 15 REST endpoints across books, users, and borrowings
- MongoDB integration with async operations
- Indexes for ISBN and email uniqueness plus borrowing lookup optimization
- Borrow/return flow with inventory availability tracking

## Project Structure

```text
BookFlow/
  app/
    api/
      books.py
      users.py
      borrowings.py
    core/
      config.py
    db/
      mongodb.py
    repositories/
      books.py
      users.py
      borrowings.py
    schemas/
      book.py
      user.py
      borrowing.py
    utils/
      object_id.py
      serializers.py
    main.py
  requirements.txt
  .env.example
```

## Setup

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Copy environment file and update values if needed:

```powershell
Copy-Item .env.example .env
```

4. Ensure MongoDB is running locally on `mongodb://localhost:27017`.

5. Start the API:

```powershell
uvicorn app.main:app --reload
```

6. Open docs:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API Endpoints

### Books (`/api/books`)

- `POST /api/books` Create book
- `GET /api/books` List books
- `GET /api/books/{book_id}` Get book by ID
- `PUT /api/books/{book_id}` Update book
- `DELETE /api/books/{book_id}` Delete book

### Users (`/api/users`)

- `POST /api/users` Create user
- `GET /api/users` List users
- `GET /api/users/{user_id}` Get user by ID
- `PUT /api/users/{user_id}` Update user
- `DELETE /api/users/{user_id}` Delete user

### Borrowings (`/api/borrowings`)

- `POST /api/borrowings` Create borrowing record
- `GET /api/borrowings` List borrowing records
- `GET /api/borrowings/{borrowing_id}` Get borrowing by ID
- `PUT /api/borrowings/{borrowing_id}/return` Return a borrowed book
- `DELETE /api/borrowings/{borrowing_id}` Delete borrowing record

### Health

- `GET /health` Health check endpoint

## Data Behavior

- New books start with `available_copies = total_copies`
- Borrowing a book decrements `available_copies`
- Returning a book increments `available_copies`
- Duplicate ISBNs and emails are rejected by unique indexes
