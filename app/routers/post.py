from fastapi import Response, status, HTTPException, Depends, APIRouter
from typing import Optional
from sqlalchemy import func
from sqlalchemy.orm import Session
from app import oauth2
from .. import models, schema
from ..database import get_db

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.get("", response_model=list[schema.PostOut])
def get_posts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
    limit: int = 10,  # query parameter to limit the number of posts returned
    # e.g. set limit=5 to return at most 5 posts
    skip: int = 0,  # query parameter to skip the first N posts (e.g. each page returns limit=10 posts, on the 2nd page, set skip=10, on the 3rd page, set skip=20.)
    search: Optional[
        str
    ] = "",  # e.g. set search="fastapi" to return posts whose titles contain "fastapi"
):
    # posts = (
    #     db.query(models.Post).filter(models.Post.owner_id == current_user.id).all()
    # )  # return all posts belonging to the current user

    # posts = (
    #     db.query(models.Post)
    #     .filter(models.Post.title.contains(search))
    #     .limit(limit)
    #     .offset(skip)
    #     .all()
    # )  # return all posts, regardless of owner
    results = (
        db.query(
            models.Post, func.count(models.Vote.post_id).label("votes")
        )  # besides columns in Post table, add a new column votes
        .join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True)
        .group_by(models.Post.id)
        .filter(models.Post.title.contains(search))
        .limit(limit)
        .offset(skip)
    ).all()
    return results


@router.post("", status_code=status.HTTP_201_CREATED, response_model=schema.Post)
def create_posts(
    post: schema.PostCreate,
    db: Session = Depends(get_db),
    # During login, the app checks the username and password. If either is invalid,
    # it won't issue a token.
    # When creating a post, FastAPI runs get_current_user first, even if user_id
    # is unused. It validates the token and reads the ID, but does not check the
    # database again. A deleted user's token may still be accepted until it expires.
    current_user: models.User = Depends(oauth2.get_current_user),
):
    post_dict = post.model_dump()
    new_post = models.Post(**post_dict, owner_id=current_user.id)
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


@router.get("/{id}", response_model=schema.PostOut)
def get_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    # post = db.query(models.Post).filter(models.Post.id == id).first()
    post = (
        db.query(
            models.Post, func.count(models.Vote.post_id).label("votes")
        )  # besides columns in Post table, add a new column votes
        .join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True)
        .group_by(models.Post.id)
        .filter(models.Post.id == id)
    ).first()

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    # Only allow the owner of the post to view it
    # if post.owner_id != current_user.id:
    #     raise HTTPException(
    #         status_code=status.HTTP_403_FORBIDDEN,
    #         detail="Not authorized to view this post",
    #     )
    return post


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    deleted_post = db.query(models.Post).filter(models.Post.id == id).first()
    if deleted_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    if deleted_post.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this post",
        )
    db.delete(deleted_post)
    db.commit()
    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )  # Don't send anything back to the client


@router.put("/{id}", response_model=schema.Post)
def update_post(
    id: int,
    post: schema.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(oauth2.get_current_user),
):
    post_dict = post.model_dump()
    updated_post = db.query(models.Post).filter(models.Post.id == id).first()
    if updated_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    if updated_post.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this post",
        )
    for key, value in post_dict.items():
        setattr(updated_post, key, value)
    db.commit()
    db.refresh(updated_post)
    return updated_post
