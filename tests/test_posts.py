import pytest
from app import schema


def test_get_all_posts(authorized_client, test_posts):
    response = authorized_client.get("/posts/")
    assert response.status_code == 200
    results = response.json()
    expected_posts = {post.id: post for post in test_posts}

    assert len(results) == len(expected_posts)
    assert {result["Post"]["id"] for result in results} == set(expected_posts)
    for result in results:
        post = result["Post"]
        expected = expected_posts[post["id"]]
        assert post["title"] == expected.title
        assert post["content"] == expected.content
        assert post["owner_id"] == expected.owner_id


def test_unauthorized_get_all_posts(client):
    response = client.get("/posts/")
    assert response.status_code == 401
    assert response.json().get("detail") == "Not authenticated"


def test_unauthorized_get_one_post(client, test_posts):
    post_id = test_posts[0].id
    response = client.get(f"/posts/{post_id}")
    assert response.status_code == 401
    assert response.json().get("detail") == "Not authenticated"


def test_get_one_post_not_found(authorized_client):
    response = authorized_client.get("/posts/999999")
    assert response.status_code == 404
    assert response.json().get("detail") == "Post not found"


def test_get_one_post(authorized_client, test_posts):
    post_id = test_posts[0].id
    response = authorized_client.get(f"/posts/{post_id}")
    print("raw response: ", response.json())
    post = schema.PostOut(**response.json())
    print("post: ", post)
    assert response.status_code == 200
    assert post.Post.id == test_posts[0].id
    assert post.Post.title == test_posts[0].title
    assert post.Post.content == test_posts[0].content
    assert post.Post.owner_id == test_posts[0].owner_id


@pytest.mark.parametrize(
    "title, content, published",
    [("New Post", "New Content", True), ("Another Post", "Another Content", False)],
)
def test_create_post(
    authorized_client, test_user, test_posts, title, content, published
):
    response = authorized_client.post(
        "/posts/",
        json={
            "title": title,
            "content": content,
            "published": published,
            "owner_id": test_user.id,
        },
    )

    assert response.status_code == 201
    created_post = response.json()
    assert created_post["title"] == title
    assert created_post["content"] == content
    assert created_post["published"] == published
    assert created_post["owner_id"] == test_user.id


def test_create_post_default_published(authorized_client, test_user, test_posts):
    title = "Default Published Post"
    content = "Default Published Content"
    response = authorized_client.post(
        "/posts/",
        json={
            "title": title,
            "content": content,
            "owner_id": test_user.id,
        },
    )
    assert response.status_code == 201
    created_post = response.json()
    assert created_post["title"] == title
    assert created_post["content"] == content
    assert created_post["published"] == True
    assert created_post["owner_id"] == test_user.id


def test_unauthorized_user_create_post(client, test_user, test_posts):
    title = "Unauthorized Post"
    content = "Unauthorized Content"
    response = client.post(
        "/posts/",
        json={
            "title": title,
            "content": content,
            "owner_id": test_user.id,
        },
    )
    assert response.status_code == 401
    assert response.json().get("detail") == "Not authenticated"


def test_unauthorized_user_delete_post(client, test_posts):
    post_id = test_posts[0].id
    response = client.delete(f"/posts/{post_id}")
    assert response.status_code == 401
    assert response.json().get("detail") == "Not authenticated"


def test_delete_post_success(authorized_client, test_posts, test_user):
    post_id = test_posts[0].id
    response = authorized_client.delete(f"/posts/{post_id}")
    assert response.status_code == 204
    # Verify the post is actually deleted
    response = authorized_client.get(f"/posts/{post_id}")
    assert response.status_code == 404
    assert response.json().get("detail") == "Post not found"


def test_delete_post_not_found(authorized_client, test_user):
    non_existent_post_id = 9999
    response = authorized_client.delete(f"/posts/{non_existent_post_id}")
    assert response.status_code == 404
    assert response.json().get("detail") == "Post not found"


def test_delete_other_user_post(authorized_client, test_posts, test_user):
    other_user_post_id = test_posts[3].id  # This post is owned by test_user2
    response = authorized_client.delete(f"/posts/{other_user_post_id}")
    assert response.status_code == 403
    assert response.json().get("detail") == "Not authorized to delete this post"


def test_update_post(authorized_client, test_posts, test_user):
    post_id = test_posts[0].id
    updated_data = {
        "title": "Updated Title",
        "content": "Updated Content",
        "published": False,
    }
    response = authorized_client.put(f"/posts/{post_id}", json=updated_data)
    assert response.status_code == 200
    updated_post = schema.Post(**response.json())
    assert updated_post.title == updated_data["title"]
    assert updated_post.content == updated_data["content"]
    assert updated_post.published == updated_data["published"]
    assert updated_post.owner_id == test_user.id


def test_update_other_user_post(authorized_client, test_posts, test_user):
    other_user_post_id = test_posts[3].id  # This post is owned by test_user2
    updated_data = {
        "title": "Updated Title",
        "content": "Updated Content",
        "published": False,
    }
    response = authorized_client.put(f"/posts/{other_user_post_id}", json=updated_data)
    assert response.status_code == 403
    assert response.json().get("detail") == "Not authorized to update this post"


def test_unauthorized_user_update_post(client, test_posts):
    post_id = test_posts[0].id
    updated_data = {
        "title": "Updated Title",
        "content": "Updated Content",
        "published": False,
    }
    response = client.put(f"/posts/{post_id}", json=updated_data)
    assert response.status_code == 401
    assert response.json().get("detail") == "Not authenticated"


def test_update_post_not_found(authorized_client, test_user):
    non_existent_post_id = 9999
    updated_data = {
        "title": "Updated Title",
        "content": "Updated Content",
        "published": False,
    }
    response = authorized_client.put(
        f"/posts/{non_existent_post_id}", json=updated_data
    )
    assert response.status_code == 404
    assert response.json().get("detail") == "Post not found"
