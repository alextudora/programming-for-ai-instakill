from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List

from app.domain.models import Post

router = APIRouter(prefix="/posts", tags=["Posts"])


class PostCreate(BaseModel):
    user_id: int
    content: str = Field(min_length=1, max_length=500)


@router.post("/", response_model=Post, status_code=201)
def create_post(post: PostCreate):
    """Create a new post[cite: 1]."""
    from app import main

    try:
        return main.post_service.create_post(
            post.user_id,
            post.content,
            spam_filter=main.spam_filter,
        )
    except ValueError as exc:
        if "not found" in str(exc).lower():
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/", response_model=List[Post])
def list_posts():
    """List all posts[cite: 1]."""
    from app.db.database import get_connection

    with get_connection() as conn:
        cursor = conn.execute("SELECT id, user_id, content, created_at, spam_status FROM post")
        return [dict(row) for row in cursor.fetchall()]


@router.get("/{post_id}", response_model=Post)
def get_post(post_id: int):
    """Retrieve a specific post by ID[cite: 1]."""
    from app.db.database import get_connection

    with get_connection() as conn:
        cursor = conn.execute("SELECT id, user_id, content, created_at, spam_status FROM post WHERE id = ?", (post_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Post not found")
        return dict(row)


@router.patch("/{post_id}", response_model=Post)
def update_post(post_id: int, content: str = Query(..., min_length=1, max_length=500)):
    """Update a post's content[cite: 1]."""
    from app.db.database import get_connection
    from app import main

    if main.spam_filter is None:
        spam_status = "unchecked"
    else:
        try:
            spam_status = "spam" if main.spam_filter.check(content).is_spam else "ok"
        except Exception:
            spam_status = "unchecked"

    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE post SET content = ?, spam_status = ? WHERE id = ? RETURNING id, user_id, content, created_at, spam_status",
            (content, spam_status, post_id)
        )
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Post not found")
        conn.commit()
        return dict(row)


@router.delete("/{post_id}", status_code=204)
def delete_post(post_id: int):
    """Delete a post by ID[cite: 1]."""
    from app.db.database import get_connection
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM post WHERE id = ?", (post_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Post not found")
        conn.commit()
