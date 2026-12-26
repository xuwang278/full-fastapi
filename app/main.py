from fastapi import FastAPI, Response, status, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from fastapi import Depends
import psycopg2
from psycopg2.extras import RealDictCursor
import time
from . import models
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


class Post(BaseModel):
    title: str
    content: str
    published: bool = True


while True:
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="full-fastapi",
            user="postgres",
            password="5512",
            cursor_factory=RealDictCursor,
        )
        cursor = conn.cursor()
        print("Database connection was successful!")
        break
    except Exception as error:
        print("Connecting to database failed")
        print("Error:", error)
        time.sleep(2)


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/sqlalchemy")
def test_posts(db: Session = Depends(get_db)):
    posts = db.query(models.Post).all()
    return {"data": posts}


@app.get("/posts")
def get_posts():
    cursor.execute("SELECT * FROM posts")
    posts = cursor.fetchall()
    return {"data": posts}


@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_posts(post: Post):
    post_dict = post.model_dump()
    cursor.execute(
        "INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING *",
        (post_dict["title"], post_dict["content"], post_dict["published"]),
    )  # do not use f-strings for SQL queries; use parameterized queries to prevent SQL injection
    new_post = cursor.fetchone()
    conn.commit()  # commit the transaction to save the new post to the database
    return {"data": new_post}


@app.get("/posts/{id}")
def get_post(id: int):
    cursor.execute(
        "SELECT * FROM posts WHERE id = %s", (str(id),)
    )  # keep the `,` to make it a tuple
    post = cursor.fetchone()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    return {"data": post}


@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int):
    cursor.execute("DELETE FROM posts WHERE id = %s RETURNING *", (str(id),))
    deleted_post = cursor.fetchone()
    if deleted_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    conn.commit()
    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )  # Don't send anything back to the client


@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    post_dict = post.model_dump()
    cursor.execute(
        "UPDATE posts SET title = %s, content = %s, published = %s WHERE id = %s RETURNING *",
        (post_dict["title"], post_dict["content"], post_dict["published"], str(id)),
    )
    updated_post = cursor.fetchone()
    if updated_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    conn.commit()
    return {"data": updated_post}
